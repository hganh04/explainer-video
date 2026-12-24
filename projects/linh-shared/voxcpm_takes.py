#!/usr/bin/env python3
"""Voice every line with VoxCPM2, the Apache-2.0 cloning model Mimvox ships.

  python voxcpm_takes.py <episode dir> --model <VoxCPM2 weights dir> [--seeds 1,2] [--only id,id]

Each speaker is cloned from cast/<who>.flac, itself designed by VoxCPM2 from the "design" text in cast/cast.json.
Vietnamese-only lines continue the Vietnamese clip; a line with English in it takes only the timbre, so that the
Vietnamese clip does not pull the English words into a Vietnamese accent. Takes land in out/takes/<id>-<seed>.wav;
copy the chosen one to voice/<id>.flac.
"""
import argparse, json, time
from pathlib import Path
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
from voxcpm.model import voxcpm as v1, voxcpm2 as v2

CAST = Path(__file__).resolve().parent / "cast"
ap = argparse.ArgumentParser()
ap.add_argument("episode", type=Path)
ap.add_argument("--model", required=True)
ap.add_argument("--seeds", default="1,2")
ap.add_argument("--only", default="")
args = ap.parse_args()
HERE = args.episode.resolve()
cast = json.loads((CAST / "cast.json").read_text("utf-8"))
device = "cuda" if torch.cuda.is_available() else "cpu"
amx = Path("/proc/cpuinfo").exists() and "amx_bf16" in Path("/proc/cpuinfo").read_text()
if device == "cpu" and not amx:  # most CPUs only emulate the checkpoint's bfloat16; AMX runs it natively, in half the memory
    for m in (v1, v2):
        m.pick_runtime_dtype = lambda *_a, **_k: "float32"

doc = json.loads((HERE / "script.json").read_text("utf-8"))
model = VoxCPM.from_pretrained(args.model, load_denoiser=False, optimize=False, local_files_only=True, device=device)
takes = HERE / "out" / "takes"
takes.mkdir(parents=True, exist_ok=True)
only = set(filter(None, args.only.split(",")))

# (take name, text, speaker, language). A line that mixes languages is recorded in "parts", each in its own language:
# in a mixed sentence the model gives the English words a Vietnamese accent. "en3:" says a lone word three times, as
# a single word is too short for the model to settle; assemble_takes.py cuts out the best one.
jobs = []
for ln in doc["lines"]:
    if only and ln["id"] not in only:
        continue
    if "parts" not in ln:
        jobs.append((ln["id"], ln["say"], ln["who"], "en" if ln.get("en") else "vi"))
    for i, part in enumerate(ln.get("parts", [])):
        lang, text = part.split(":", 1)
        jobs.append((f"{ln['id']}.{i}", " ".join([f"{text}."] * 3) if lang == "en3" else text, ln["who"], lang[:2]))

for seed in map(int, args.seeds.split(",")):
    for name, text, who, lang in jobs:
        out = takes / f"{name}-{seed}.wav"
        if out.exists():
            continue
        ref, t = str(CAST / f"{who}.flac"), time.time()
        extra = {} if lang == "en" else {"prompt_wav_path": ref, "prompt_text": cast[who]["ref_text"]}
        torch.manual_seed(seed)
        with torch.inference_mode():
            w = model.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10, **extra)
        w = np.asarray(w, np.float32).reshape(-1)
        sr = model.tts_model.sample_rate
        sf.write(out, w * min(1, 0.97 / np.abs(w).max()), sr, subtype="PCM_24")
        print(f"{out.name} {len(w) / sr:.1f}s in {time.time() - t:.0f}s", flush=True)
print("ALLDONE", flush=True)
