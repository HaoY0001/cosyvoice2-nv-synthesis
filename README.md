# CosyVoice2-NV-Synthesis

Official inference and evaluation code for **"Preference Optimization for Non-Verbal Vocalization Synthesis"** ([arXiv:2608.24163](https://arxiv.org/abs/2608.24163)).

This repository is built on [CosyVoice2](https://github.com/FunAudioLLM/CosyVoice) (`Apache-2.0`) supporting 18 inline non-verbal vocalization (NV) tags, along with the `evaluation/` pipeline on the augmented [NV-Bench](https://huggingface.co/datasets/CharlesNi/NV-Bench). *(For general upstream CosyVoice documentation, see [`README_COSYVOICE.md`](README_COSYVOICE.md).)*

---

## Repository Structure

```text
.
├── evaluation/
│   ├── nv-bench/                 # Modified evaluation data derived from CharlesNi/NV-Bench
│   ├── nvasr/                    # [Download separately] CharlesNi/Multilingual-NVASR weights
│   ├── scripts/                  # Python scripts for TTS inference, ASR inference, and evaluation
│   ├── run_inference.sh          # Run TTS inference on the augmented NV-Bench
│   ├── run_eval_single_tag.sh    # Run ASR evaluation on the singe-tag subset of the augmented NV-Bench
│   └── run_eval_multi_tag.sh     # Run ASR evaluation on the multi-tag subset of the augmented NV-Bench
├── sft_loss_models/              # [Download separately] SFT baseline checkpoint 
└── cer_utmos04_models/           # [Download separately] NV-DPO checkpoint
```

---

## 1. Download Models

### A. TTS Checkpoints (`sft_loss_models` & `cer_utmos04_models`)
Download both checkpoints from [our Hugging Face repository](https://huggingface.co/HaoY0001/cosyvoice2-nv-synthesis) directly into the **root directory** of this repository.


### B. Evaluation ASR Model (`CharlesNi/Multilingual-NVASR`)
Create `evaluation/nvasr/` and download all files from [CharlesNi/Multilingual-NVASR](https://huggingface.co/CharlesNi/Multilingual-NVASR) into it.


---

## 2. Environment Setup

Inference and evaluation require **two separate environments** (one for CosyVoice 2, one for Multilingual-NVASR).

### Environment 1: CosyVoice 2 (for TTS Inference)
Follow the standard CosyVoice 2 installation (see [`README_COSYVOICE.md`](README_COSYVOICE.md#install)):


### Environment 2: Multilingual-NVASR (for Evaluation)
Create a separate Conda environment following the official [Multilingual-NVASR](https://huggingface.co/CharlesNi/Multilingual-NVASR), then install the additional dependencies required by our evaluation scripts:

```bash
pip install cn2an pypinyin
```

---

## 3. Running Inference & Evaluation

### Step 1: Generate Synthesized Speech (CosyVoice 2 Env)
Activate the `cosyvoice` environment, decompress the prompt audios of NV-Bench and run `run_inference.sh` inside `evaluation/`:

```bash
conda activate cosyvoice
cd evaluation

mkdir nv-bench/zh_multi/prompt_wav
tar -xzvf nv-bench/zh_multi/prompt_wav.tar.gz -C nv-bench/zh_multi/prompt_wav --strip-components=1

mkdir nv-bench/zh_single/prompt_wav
tar -xzvf nv-bench/zh_single/prompt_wav.tar.gz -C nv-bench/zh_single/prompt_wav --strip-components=1

bash run_inference.sh
```

### Step 2: Evaluate Generated Audio (NVASR Env)
Activate the `nvasr` environment, then run `run_eval_single_tag.sh` and `run_eval_multi_tag.sh` inside `evaluation/`:

```bash
conda activate nvasr
cd evaluation
bash run_eval_single_tag.sh
bash run_eval_multi_tag.sh
```

---

## License & Attribution

* **Source Code:** Built on [CosyVoice](https://github.com/FunAudioLLM/CosyVoice) and licensed under `Apache-2.0`.
* **Evaluation Data (`evaluation/nv-bench/`):** Modified from [CharlesNi/NV-Bench](https://huggingface.co/datasets/CharlesNi/NV-Bench) and licensed under `CC BY-NC-SA 4.0`.
* **TTS Checkpoints (`sft_loss_models/`, `cer_utmos04_models/`):** Hosted at  [our Hugging Face repository](https://huggingface.co/HaoY0001/cosyvoice2-nv-synthesis) and licensed under `CC BY-NC-SA 4.0`.
* **Evaluation ASR Model (`evaluation/nvasr/`):** Downloaded separately from [CharlesNi/Multilingual-NVASR](https://huggingface.co/CharlesNi/Multilingual-NVASR) and licensed under `CC BY-NC 4.0`.

---

## Citation

If you find this code or our paper useful in your research, please cite:

```
@article{li2026preference,
  title={Preference optimization for non-verbal vocalization synthesis},
  author={Li, Haoyang and Xu, Chenglin and Zhao, Junchuan and Cao, Yuang and Xue, Liumeng and Guo, Yiwen and Chng, Eng Siong},
  journal={arXiv preprint arXiv:2608.24163},
  year={2026}
}
```
