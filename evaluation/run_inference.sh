#!/usr/bin/env bash

exp_name=cer_utmos04

model_dir=../${exp_name}_models/CosyVoice2-0.5B
dest_data_root=inference_results/${exp_name}_models
error_log_root=inference_results/error_log/${exp_name}_models

seed=42
max_num=-1

mkdir -p "$dest_data_root"
mkdir -p "$error_log_root"

for subset in zh_single zh_single_added zh_multi; do
    echo "Processing ${subset}..."

    input_wav=nv-bench/${subset}/prompt_wav.scp
    input_wav_text=nv-bench/${subset}/prompt_text
    input_text=nv-bench/${subset}/text

    dest_data_dir=${dest_data_root}/${subset}
    error_log=${error_log_root}/${subset}.json

    mkdir -p "$dest_data_dir"

    python scripts/tts_inference.py \
        --input_wav "$input_wav" \
        --input_wav_text "$input_wav_text" \
        --input_text "$input_text" \
        --des_dir "$dest_data_dir" \
        --ref_model "$model_dir" \
        --seed "$seed" \
        --max_count "$max_num" \
        --error_log "$error_log"
done
