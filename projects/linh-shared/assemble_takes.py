#!/usr/bin/env python3
"""Join the chosen takes from out/takes/ into voice/<line id>.flac.

Usage: assemble_takes.py <episode dir>. picks.json: {"<line id>": ["<take>", ...]}. "narr3.1-2#1" is the second utterance in that take (for "en3:" parts);
a number between takes is the pause in seconds.
"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()  # episode directory


def utterances(x, sr, gap=0.12):
    """[start, end) of each stretch of speech, split at silences longer than ``gap`` seconds."""
    hop = sr // 100
    r = np.sqrt(np.mean(x[: len(x) // hop * hop].reshape(-1, hop) ** 2, axis=1))
    on = np.flatnonzero(r > 0.02 * r.max())
    cuts = np.flatnonzero(np.diff(on) > gap * 100)
    return [(on[a] * hop, (on[b] + 1) * hop) for a, b in zip(np.r_[0, cuts + 1], np.r_[cuts, len(on) - 1])]


def clip(name):
    take, _, nth = name.partition("#")
    x, sr = sf.read(HERE / take if "/" in take else HERE / "out" / "takes" / f"{take}.wav", dtype="float32")
    u = utterances(x, sr)
    a, b = u[int(nth)] if nth else (u[0][0], u[-1][1])
    x = x[max(0, a - sr // 50): b + sr // 25].copy()  # keep the breath of onsets and final consonants
    n = sr // 100
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    voiced = np.abs(x) > 0.05 * np.abs(x).max()
    return x * (0.1 / np.sqrt(np.mean(x[voiced] ** 2))), sr


if __name__ == "__main__":
    (HERE / "voice").mkdir(exist_ok=True)
    for line, picks in json.loads((HERE / "picks.json").read_text("utf-8")).items():
        out = []
        for p in picks:
            if isinstance(p, str):
                x, sr = clip(p)
            else:
                x = np.zeros(int(p * sr), np.float32)
            out.append(x)
        y = np.concatenate(out)
        sf.write(HERE / "voice" / f"{line}.flac", y * min(1, 0.97 / np.abs(y).max()), sr, subtype="PCM_24")
        print(line, f"{len(y) / sr:.2f}s", *picks)
