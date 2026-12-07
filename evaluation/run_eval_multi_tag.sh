#!/usr/bin/env bash

exp_name=cer_utmos04

wav_data_root=inference_results/${exp_name}_models
output_data_root=asr_results/${exp_name}

mkdir -p "$output_data_root"

for subset in zh_multi; do
	echo "Processing ${subset} (ASR)..."
	python scripts/asr_inference.py \
		--text_path nv-bench/${subset}/text \
		--wav_scp_path ${wav_data_root}/${subset}/wav.scp \
		--output_json_path ${output_data_root}/${subset}.json
done

for subset in zh_multi; do
	echo "Processing ${subset} (CER)..."
	python scripts/compute_cer_nvbench.py \
		--pred_path ${output_data_root}/${subset}.json \
		--gt_path nv-bench/${subset}/text \
		--per_utt_output ${output_data_root}/${subset}_cer_per_utt.json \
		--summary_output ${output_data_root}/${subset}_cer_test_average.json
done

