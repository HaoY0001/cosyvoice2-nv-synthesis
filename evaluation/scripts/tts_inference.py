import argparse
import logging
import os
from tqdm import tqdm
import torch
import torchaudio
from cosyvoice.cli.cosyvoice import CosyVoice2
from cosyvoice.utils.file_utils import load_wav
from cosyvoice.utils.common import set_all_random_seed
import json
import re

logger = logging.getLogger()


def main():

    cosyvoice = CosyVoice2(args.ref_model)
    set_all_random_seed(args.seed)

    utt2wav, utt2text, text2gen = {}, {}, {}
    with open(args.input_wav) as f:
        for l in f:
            l = l.split('\n')[0].split()
            utt2wav[l[0]] = l[1]
    with open(args.input_wav_text) as f:
        for l in f:
            l = l.split('\n')[0].split()
            utt2text[l[0]] = ' '.join(l[1:])
    with open(args.input_text) as f:
        for l in f:
            l = l.split('\n')[0].split()
            text2gen[l[0]] = ' '.join(l[1:])

    os.makedirs('{}/wav'.format(args.des_dir), exist_ok=True)
    counter = 0
    failed_wavs = []
    with open('{}/wav.scp'.format(args.des_dir), 'w') as f:
        for utt, wav in tqdm(utt2wav.items()):
            try:
                if args.max_count == -1:
                    pass
                elif counter >= args.max_count:
                    break

                speech_list = [] 

                for _, j in enumerate(cosyvoice.inference_zero_shot(text2gen[utt], utt2text[utt], wav, stream=False, text_frontend=False)):
                    speech_list.append(j['tts_speech'])
                cand_wav = os.path.abspath('{}/wav/{}'.format(args.des_dir, utt+'.wav'))
                torchaudio.save(cand_wav, torch.concat(speech_list, dim=1), cosyvoice.sample_rate, backend='soundfile')
                f.write('{} {}\n'.format(utt, cand_wav))
                counter += 1


            except Exception as e:
                failed_wavs.append(utt)
                print(f"[ERROR] Failed on {utt}: {e}")
    print(failed_wavs)
    if args.error_log != "n":
        with open(args.error_log, "w", encoding="utf-8") as f:
            json.dump(failed_wavs, f, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--input_wav',
                        type=str)
    parser.add_argument('--input_wav_text',
                        type=str)
    parser.add_argument('--input_text',
                        type=str)
    parser.add_argument('--des_dir',
                        type=str)
    parser.add_argument('--ref_model',
                        type=str)
    parser.add_argument('--seed',
                        type=int)
    parser.add_argument('--max_count',
                        type=int)
    parser.add_argument('--error_log',
                        type=str,
                        default="n")
    args = parser.parse_args()
    main()
