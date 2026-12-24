#!/usr/bin/env python3
"""Score and foley for an episode (sound_mix.py <episode dir>, cues in its cues.py): voice + recorded SFX + a music cue per story beat -> out/mix.wav (-14 LUFS).

Sounds are in sound/, exported from the stickman-video-director library; see sound/CREDITS.md for the attribution
that has to go in the video description. Cue times follow timeline.js, so a new voice keeps everything in sync.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter1d

HERE, SHARED, SR = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent, 48000
TL = json.loads(re.search(r"export default (.*);", (HERE / "timeline.js").read_text("utf-8")).group(1))
FILES = {a["id"]: d / a["path"] for d in (SHARED / "sound", HERE / "sound") if (d / "audio-selection.json").exists()  # shared, then the episode's own
         for a in json.loads((d / "audio-selection.json").read_text("utf-8"))["assets"]}
L, S, DUR = TL["lines"], TL["scenes"], TL["dur"]
N = round(DUR * SR)
s, e = (lambda i: L[i]["s"]), (lambda i: L[i]["e"])
mid = lambda i, u: s(i) + (e(i) - s(i)) * u
db = lambda x: 10 ** (x / 20)


def decode(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


cues = {"L": L, "S": S, "DUR": DUR, "s": s, "e": e, "mid": mid}
exec(compile((HERE / "cues.py").read_text("utf-8"), str(HERE / "cues.py"), "exec"), cues)
MUSIC, FX = cues["MUSIC"], cues["FX"]


def main():
    voice = np.zeros((N, 2))
    v = decode(HERE / "out" / "voice.wav", 1)[:N]
    voice[: len(v)] = v  # mono, centred
    talk = np.sqrt(uniform_filter1d(voice[:, 0] ** 2, int(.05 * SR))) > .008
    # duck: ease down just before a phrase, hold through its short gaps, ease up after
    hold = uniform_filter1d(talk.astype(float), int(.5 * SR)) > .02
    duck = uniform_filter1d(hold.astype(float), int(.22 * SR))
    music, fx, cache = np.zeros((N, 2)), np.zeros((N, 2)), {}
    for name, a, b, off, fi, fo, lvl in MUSIC:
        x = cache.setdefault(name, decode(FILES[name]))[int(off * SR): int((off + b - a) * SR)].copy()
        x *= db(-24 + lvl) / np.sqrt(np.mean(x ** 2))
        for n, end in ((int(fi * SR), 0), (int(fo * SR), 1)):
            ramp = np.sin(np.linspace(0, np.pi / 2, n))[:, None]
            if end: x[-n:] *= ramp[::-1]
            else: x[:n] *= ramp
        i = int(a * SR); x = x[: N - i]; music[i: i + len(x)] += x
    music *= db(-9.5 * duck)[:, None]
    for t, name, peak, pan in FX:
        x = cache.setdefault(name, decode(FILES[name]))
        x = x[: int(3 * SR)] * db(peak) / np.abs(x).max() * [min(1, 1 - pan), min(1, 1 + pan)]
        k = min(len(x), int(.02 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
        i = int(max(0, t) * SR); x = x[: N - i]; fx[i: i + len(x)] += x
    out = HERE / "out"
    mix = (voice + music + fx).astype(np.float32)
    src = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *src, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], input=mix.tobytes(), capture_output=True).stderr.decode()
    gain = -13.7 - float(re.findall(r"I:\s+(-[\d.]+) LUFS", log)[-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit={db(-1.6):.4f}:attack=3:release=60:level=0,aresample={SR}",
                    "-c:a", "pcm_s24le", str(out / "mix.wav")], input=mix.tobytes(), check=True)
    np.savez_compressed(out / "stems.npz", voice=voice[::6].astype("f4"), music=music[::6].astype("f4"), fx=fx[::6].astype("f4"))
    print(f"{len(FX)} effects, {len(MUSIC)} music cues, {gain:+.1f} dB")


if __name__ == "__main__":
    main()
