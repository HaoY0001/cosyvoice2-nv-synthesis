import re
import json
import argparse
import unicodedata
import cn2an
from collections import defaultdict
from pypinyin import lazy_pinyin, Style

TAG_NORMALIZATION = {
    "[laughter]": "[Laughter]",
    "[cough]": "[Cough]",
    "[sigh]": "[Sigh]",
}

def normalize_nv_tags(text):
    if text is None:
        return ""

    for old, new in TAG_NORMALIZATION.items():
        text = re.sub(re.escape(old), new, text, flags=re.IGNORECASE)

    return text


def normalize_arabic_numbers(text):
    def replace_number(match):
        number = match.group()
        try:
            return cn2an.an2cn(number, "low")
        except (ValueError, TypeError):
            return number

    return re.sub(r"\d+", replace_number, text)


def normalize_text(text, remove_punc=True, remove_angle_tags=True):
    if text is None:
        return ""

    text = normalize_nv_tags(text)

    if remove_angle_tags:
        text = re.sub(r"<\|.*?\|>", "", text)

    text = unicodedata.normalize("NFKC", text)

    text = normalize_arabic_numbers(text)

    if remove_punc:
        text = re.sub(r"[^\w\s\u4e00-\u9fff\[\]]", "", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def text_to_pinyin_tokens(text):
    toks = []
    parts = re.split(r"(\[.*?\])", text)

    for p in parts:
        if not p:
            continue

        if re.fullmatch(r"\[.*?\]", p):
            toks.append(("TAG", p))
        else:
            for py in lazy_pinyin(p, style=Style.TONE3, errors="default"):
                py = py.strip()
                if py:
                    toks.append(("PINYIN", py))

    return toks


def extract_tag_tokens(t):
    return [x for x in t if x[0] == "TAG"]


def extract_pinyin_tokens(t):
    return [x for x in t if x[0] == "PINYIN"]


def weighted_edit_distance(ref, hyp, tag_weight=1):
    n, m = len(ref), len(hyp)
    dp = [[0] * (m + 1) for _ in range(n + 1)]

    c = lambda t: tag_weight if t[0] == "TAG" else 1

    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] + c(ref[i - 1])

    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] + c(hyp[j - 1])

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sub = 0 if ref[i - 1] == hyp[j - 1] else max(
                c(ref[i - 1]), c(hyp[j - 1])
            )

            dp[i][j] = min(
                dp[i - 1][j] + c(ref[i - 1]),
                dp[i][j - 1] + c(hyp[j - 1]),
                dp[i - 1][j - 1] + sub
            )

    return dp[n][m]


def compute(ref, hyp, mode="all", tag_weight=1):
    rt = text_to_pinyin_tokens(normalize_text(ref))
    ht = text_to_pinyin_tokens(normalize_text(hyp))

    if mode == "pinyin":
        rt = extract_pinyin_tokens(rt)
        ht = extract_pinyin_tokens(ht)

    elif mode == "tag":
        rt = extract_tag_tokens(rt)
        ht = extract_tag_tokens(ht)

    dist = weighted_edit_distance(rt, ht, tag_weight)

    denom = sum(
        tag_weight if x[0] == "TAG" else 1 for x in rt
    )

    return dist, denom, rt, ht


def load_gt(path):
    d = {}

    with open(path, encoding="utf8") as f:
        for l in f:
            l = l.strip()
            if l:
                k, t = l.split(" ", 1)
                d[k] = t

    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred_path", required=True)
    ap.add_argument("--gt_path", required=True)
    ap.add_argument("--per_utt_output", required=True)
    ap.add_argument("--summary_output", required=True)
    args = ap.parse_args()

    with open(args.pred_path, encoding="utf8") as f:
        pred = json.load(f)

    gt = load_gt(args.gt_path)
    res = {}

    sum_dist = defaultdict(float)
    sum_denom = defaultdict(float)

    for uid, item in pred.items():
        if uid not in gt or item.get("nvasr") is None:
            continue

        ref = gt[uid]
        hyp = item["nvasr"]

        d1, n1, rt, ht = compute(ref, hyp, "all", 1)
        d2, n2, _, _ = compute(ref, hyp, "pinyin", 1)
        d3, n3, _, _ = compute(ref, hyp, "tag", 1)

        res[uid] = {
            "overall_cer": None if n1 == 0 else d1 / n1,
            "cer_wo_tag": None if n2 == 0 else d2 / n2,
            "cer_tag_only": None if n3 == 0 else d3 / n3,
        }

        sum_dist["overall_cer"] += d1
        sum_denom["overall_cer"] += n1

        sum_dist["cer_wo_tag"] += d2
        sum_denom["cer_wo_tag"] += n2

        sum_dist["cer_tag_only"] += d3
        sum_denom["cer_tag_only"] += n3

    micro_val = lambda key: (
        sum_dist[key] / sum_denom[key]
        if sum_denom[key] > 0 else None
    )

    summary = {
        "overall": {
            "overall_cer": micro_val("overall_cer"),
            "cer_wo_tag": micro_val("cer_wo_tag"),
            "cer_tag_only": micro_val("cer_tag_only"),
        },
        "micro_raw_stats": {
            "overall_dists": dict(sum_dist),
            "overall_denoms": dict(sum_denom),
        }
    }

    with open(args.per_utt_output, "w", encoding="utf8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    with open(args.summary_output, "w", encoding="utf8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(json.dumps(summary["overall"], indent=2))


if __name__ == "__main__":
    main()

