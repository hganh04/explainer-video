#!/usr/bin/env python3
"""Voice every line with VoxCPM2, the Apache-2.0 cloning model Mimvox ships.

  python voxcpm_takes.py --model <VoxCPM2 weights dir> [--seeds 1,2] [--only id,id]

Each speaker is cloned from cast/<who>.flac, itself designed by VoxCPM2 from the "design" text in script.json.
Vietnamese-only lines continue the Vietnamese clip; a line with English in it takes only the timbre, so that the
Vietnamese clip does not pull the English words into a Vietnamese accent. Takes land in out/takes/<id>-<seed>.wav;
copy the chosen one to voice/<id>.flac.
"""
import argparse, json, time
from pathlib import Path
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
from voxcpm.model import voxcpm as v1, voxcpm2 as v2

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--seeds", default="1,2")
ap.add_argument("--only", default="")
args = ap.parse_args()
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cpu":  # most CPUs only emulate the checkpoint's bfloat16
    for m in (v1, v2):
        m.pick_runtime_dtype = lambda *_a, **_k: "float32"

doc = json.loads((HERE / "script.json").read_text("utf-8"))
model = VoxCPM.from_pretrained(args.model, load_denoiser=False, optimize=False, local_files_only=True, device=device)
takes = HERE / "out" / "takes"
takes.mkdir(parents=True, exist_ok=True)
only = set(filter(None, args.only.split(",")))
for seed in map(int, args.seeds.split(",")):
    for ln in doc["lines"]:
        out = takes / f"{ln['id']}-{seed}.wav"
        if out.exists() or (only and ln["id"] not in only):
            continue
        ref, t = str(HERE / "cast" / f"{ln['who']}.flac"), time.time()
        extra = {} if ln.get("en") else {"prompt_wav_path": ref, "prompt_text": doc["cast"][ln["who"]]["ref_text"]}
        torch.manual_seed(seed)
        with torch.inference_mode():
            w = model.generate(text=ln.get("tts", ln["say"]), reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10, **extra)
        w = np.asarray(w, np.float32).reshape(-1)
        sr = model.tts_model.sample_rate
        sf.write(out, w * min(1, 0.97 / np.abs(w).max()), sr, subtype="PCM_24")
        print(f"{out.name} {len(w) / sr:.1f}s in {time.time() - t:.0f}s", flush=True)
print("ALLDONE", flush=True)
