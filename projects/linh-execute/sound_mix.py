#!/usr/bin/env python3
"""Score and foley for the episode: voice + recorded SFX + a music cue per story beat -> out/mix.wav (-14 LUFS).

Sounds are in sound/, exported from the stickman-video-director library; see sound/CREDITS.md for the attribution
that has to go in the video description. Cue times follow timeline.js, so a new voice keeps everything in sync.
"""
import json, re, subprocess
from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter1d

HERE, SR = Path(__file__).resolve().parent, 48000
TL = json.loads(re.search(r"export default (.*);", (HERE / "timeline.js").read_text("utf-8")).group(1))
FILES = {a["id"]: HERE / "sound" / a["path"] for a in json.loads((HERE / "sound" / "audio-selection.json").read_text("utf-8"))["assets"]}
L, S, DUR = TL["lines"], TL["scenes"], TL["dur"]
N = round(DUR * SR)
s, e = (lambda i: L[i]["s"]), (lambda i: L[i]["e"])
mid = lambda i, u: s(i) + (e(i) - s(i)) * u
db = lambda x: 10 ** (x / 20)


def decode(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


# ---- music: (track, film start, film end, track offset, fade in, fade out, level dB) ----
scratch = e("client1") + 0.85            # the signature turns out to be missing: record scratch, music dies
countdown = e("narr2") + 0.1
MUSIC = [
    ("bgm-scheming-weasel-faster", 0.0, e("linh1") + 0.14, 0.25, 0.02, 0.02, 0),
    ("bgm-carefree", S["title"]["s"] + 0.1, scratch, 0.2, 0.05, 0.02, 0),
    ("bgm-sneaky-snitch", S["quiz"]["s"] + 0.35, S["answer"]["s"] - 0.1, 0.25, 0.1, 0.35, 0),
    ("bgm-easy-lemon", S["answer"]["s"] + 0.1, S["risk"]["s"] + 0.1, 0.3, 0.1, 0.3, -1),
    ("bgm-easy-lemon", S["tip"]["s"], S["cliff"]["s"] + 0.2, 9.3, 0.4, 0.6, -1),
    ("bgm-sneaky-snitch", S["cliff"]["s"] + 0.3, DUR, 0.25, 0.2, 1.2, 0),
]

# ---- effects: (time, sound, peak dBFS, pan) ----
SW, K, RPG, ST = "artisticdude-swishes-swish-", "kenney-interface-", "kenney-rpg-", "owlish-home-202-paper-stationery-stationery-"
IMP, JIN, PHONE = "kenney-impact-impact-", "kenney-jingles-jingles-", "owlish-home-202-phone-phone2"
FX = [
    # cold open: the boss rings, Linh squirms, the story rewinds
    (0.0, IMP + "soft-heavy-001", -9, 0), (0.02, PHONE, -17, -.3), (0.27, PHONE, -17, -.3),
    (s("linh1") - .1, "ez-boings-bung-01", -17, 0), (e("linh1") + .12, "record-scratch-160909-raccoonanimator-scratch-speed", -12, 0),
    # title card lands word by word
    (S["title"]["s"] + .2, IMP + "wood-medium-000", -14, -.2), (S["title"]["s"] + .45, IMP + "wood-medium-002", -13, .2),
    # the email
    (S["email"]["s"], SW + "7", -15, 0), (S["email"]["s"] + .2, K + "confirmation-002", -17, 0),
    (mid("boss2", .4), ST + "10", -20, 0), (s("linh2") - .1, "rubberduck-water-40-bubble-02", -16, .2),
    (e("linh2") + .02, JIN + "steel08", -17, .2),
    # the call: money goes out, paper slides in unsigned, sad trombone
    (S["call"]["s"], SW + "8", -15, 0), (s("linh3") - .1, "rubberduck-water-40-bubble-02", -17, -.2), (s("client1") - .1, "rubberduck-water-40-bubble-02", -17, .2),
    (e("client1") + .1, RPG + "handle-coins", -11, .1), (e("client1") + .25, "owlish-home-202-money-money-16", -14, .2), (e("client1") + .3, K + "confirmation-004", -18, 0),
    (scratch, "record-scratch-160909-raccoonanimator-scratch-speed", -12, 0), (scratch + .1, ST + "08", -15, -.2),
    (scratch + .42, JIN + "sax07", -16, 0),
    # quiz: a tick and a tock per second, then the bell
    *[(countdown + i / 2, IMP + ("wood-light-000" if i % 2 == 0 else "wood-light-003"), -15 if i % 2 == 0 else -19, -.15 if i % 2 == 0 else .15) for i in range(10)],
    (countdown + 5, IMP + "bell-heavy-003", -13, 0),
    # answer: the pen signs, then goods and money change hands
    (S["answer"]["s"] + .02, SW + "9", -16, 0), (mid("narr3", .55), ST + "02", -15, -.1), (e("narr3") + .08, JIN + "steel10", -18, 0),
    (s("narr4") - .3, SW + "7", -16, 0), (s("narr4") + .5, IMP + "wood-heavy-001", -20, -.3), (s("narr4") + .95, "owlish-home-202-money-money-03", -21, .3),
    # risk: money tick, missing signature, low "ba-dum"
    (S["risk"]["s"], SW + "8", -15, 0), (s("narr5") + .2, K + "confirmation-001", -18, -.1), (mid("narr5", .38), IMP + "soft-heavy-002", -10, 0),
    (mid("narr5", .38) + .02, K + "error-005", -20, 0), (e("narr5") + .05, "kevin-rimshot-bah-dum", -10, 0),
    # memory tip: three documents put down, then signed
    (S["tip"]["s"] + .02, SW + "9", -17, 0),
    *[(mid("narr6", u), RPG + f"book-place{i + 1}", -15, p) for i, (u, p) in enumerate([(.36, -.3), (.51, 0), (.65, .3)])],
    (mid("narr6", .78), ST + "32", -18, 0), (s("narr7") - .1, RPG + "book-flip1", -14, 0),
    # Linh rewrites the message: typing, then send
    (S["rewrite"]["s"], SW + "7", -16, 0),
    *[(mid("linh4", u) + k * .085 + (k * 7 % 5) * .009, K + f"click-00{k * 3 % 5 + 1}", -25 + (k * 5 % 3), .1) for u in (0, .12, .27, .5, .72) for k in range(6)],
    (e("linh4") + .1, SW + "6", -14, .3), (e("linh4") + .22, K + "confirmation-001", -16, .2),
    # cliffhanger: same email ping, a puzzled lift, rimshot
    (S["cliff"]["s"] + .3, K + "confirmation-002", -16, 0), (mid("boss3", .55), ST + "10", -20, 0), (s("linh5") - .1, "rubberduck-water-40-bubble-02", -16, .2),
    (e("linh5") + .04, K + "question-003", -16, .2), (s("narr9") - .1, IMP + "wood-medium-002", -15, 0), (e("narr9") + .1, "kevin-rimshot-kdum-keesh", -11, 0),
]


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
