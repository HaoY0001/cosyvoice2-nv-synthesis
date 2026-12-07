import json
import argparse

from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess

def main():
    parser = argparse.ArgumentParser(description="Create ASR results JSON")
    parser.add_argument("--text_path", required=True, help="Path to text file")
    parser.add_argument("--wav_scp_path", required=True, help="Path to wav.scp file")
    parser.add_argument("--output_json_path", required=True, help="Output JSON path")
    args = parser.parse_args()

    nvasr_model = AutoModel(model="nvasr")

    wav_dict = {}
    with open(args.wav_scp_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(maxsplit=1)
            if len(parts) == 2:
                utt_id, path = parts
                wav_dict[utt_id] = path

    asr_results = {}

    with open(args.text_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(maxsplit=1)
            if len(parts) < 2:
                continue

            utt_id, text = parts

            nvasr_res = nvasr_model.generate(
                    input=wav_dict[utt_id],
                    language="zh",
                    use_itn=True,)
            asr_results[utt_id] = {"nvasr" : nvasr_res[0]["text"]}

    with open(args.output_json_path, "w", encoding="utf-8") as f:
        json.dump(asr_results, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(asr_results)} entries to {args.output_json_path}")

if __name__ == "__main__":
    main()

