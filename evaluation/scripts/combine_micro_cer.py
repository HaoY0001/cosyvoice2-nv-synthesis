import json
import argparse
from collections import defaultdict

def main():
    ap = argparse.ArgumentParser(description="Aggregate micro CER metrics across multiple summary files.")
    ap.add_argument("--summary_paths", nargs="+", required=True, help="List of summary JSON files from compute_cer_nvbench.py.")
    ap.add_argument("--output_path", required=True, help="Path to save the combined summary output.")
    args = ap.parse_args()

    # Accumulate distances and denominators globally
    total_dist = defaultdict(float)
    total_denom = defaultdict(float)
    
    for path in args.summary_paths:
        with open(path, encoding="utf8") as f:
            data = json.load(f)
            
        stats = data.get("micro_raw_stats", {})
        if not stats:
            print(f"Warning: No 'micro_raw_stats' found in {path}. Skipping.")
            continue
            
        # Sum overall categories
        for k, v in stats.get("overall_dists", {}).items():
            total_dist[k] += v
        for k, v in stats.get("overall_denoms", {}).items():
            total_denom[k] += v
            
    # Calculate global micro CER values
    overall_categories = ["overall_cer", "cer_wo_tag", "cer_tag_only"]
    aggregated_overall = {}
    for cat in overall_categories:
        denom = total_denom.get(cat, 0.0)
        aggregated_overall[cat] = total_dist.get(cat, 0.0) / denom if denom > 0 else 0.0

    # Construct final combined summary
    combined_summary = {
        "overall": aggregated_overall,
    }

    # Save to output file
    with open(args.output_path, "w", encoding="utf8") as f:
        json.dump(combined_summary, f, ensure_ascii=False, indent=2)

    # Print results to console
    print("=== Aggregated Micro-level Overall CER ===")
    print(json.dumps(combined_summary["overall"], indent=2))

if __name__ == "__main__":
    main()
