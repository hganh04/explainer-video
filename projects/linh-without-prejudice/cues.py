"""Music and effects for this episode. sound_mix.py runs this with s(line), e(line), mid(line, 0..1), S[scene], DUR."""

cut = mid("linh2", 0.84)      # Linh strikes the line out
countdown = e("narr2") + 0.1
punchline = e("opp2") + 0.12

# (track, film start, film end, track offset, fade in, fade out, level dB)
MUSIC = [  # none of these is in episode 1
    ("bgm-decisions", 0.0, e("linh1") + 0.14, 1.62, 0.02, 0.02, 0),
    ("bgm-quirky-dog", S["title"]["s"] + 0.1, S["send"]["s"] - 0.05, 0.25, 0.05, 0.25, 0),
    ("bgm-marty-gots-a-plan", S["send"]["s"] + 0.05, punchline, 0.15, 0.05, 0.03, 2),
    ("bgm-investigations", S["quiz"]["s"] + 0.35, S["answer"]["s"] - 0.1, 0.25, 0.1, 0.35, 0),
    ("bgm-bossabossa", S["answer"]["s"] + 0.1, s("narr8") - 0.15, 0.12, 0.1, 0.35, -1),
    ("bgm-bossabossa", S["rewrite"]["s"], S["cliff"]["s"] + 0.2, 32.0, 0.4, 0.6, -1),
    ("bgm-sneaky-adventure", S["cliff"]["s"] + 0.3, DUR, 0.45, 0.2, 1.2, -4),
]

SW, K, RPG, ST = "artisticdude-swishes-swish-", "kenney-interface-", "kenney-rpg-", "owlish-home-202-paper-stationery-stationery-"
IMP, JIN, PHONE, POP = "kenney-impact-impact-", "kenney-jingles-jingles-", "owlish-home-202-phone-phone2", "rubberduck-water-40-bubble-02"
SCRATCH = "record-scratch-160909-raccoonanimator-scratch-speed"
# (time, sound, peak dBFS, pan)
FX = [
    (0.0, IMP + "soft-heavy-001", -9, 0), (0.02, PHONE, -17, -.3), (0.27, PHONE, -17, -.3),
    (s("linh1") - .1, "ez-boings-bung-01", -17, 0), (e("linh1") + .12, SCRATCH, -12, 0),
    (S["title"]["s"] + .2, IMP + "wood-medium-000", -14, -.2), (S["title"]["s"] + .45, IMP + "wood-medium-002", -13, .2),
    # the draft letter; Linh crosses out the first line
    (S["email"]["s"], SW + "7", -15, 0), (S["email"]["s"] + .2, K + "confirmation-002", -17, 0), (s("boss1"), ST + "10", -20, 0),
    (s("linh2") - .1, POP, -16, .2), (mid("linh2", .6), POP, -18, .2), (cut, ST + "10", -14, -.1), (cut + .4, "fupi-erase-erase-0", -18, -.1),
    # it flies off and lands on the wrong desk
    (S["send"]["s"] + .1, SW + "9", -14, -.4), (S["send"]["s"] + .3, ST + "08", -14, -.2), (S["send"]["s"] + 1.0, RPG + "book-place2", -13, .1),
    (s("opp2") - .1, POP, -17, 0), (punchline, JIN + "pizzi07", -16, 0),
    *[(countdown + i / 2, IMP + ("wood-light-000" if i % 2 == 0 else "wood-light-003"), -15 if i % 2 == 0 else -19, -.15 if i % 2 == 0 else .15) for i in range(10)],
    (countdown + 5, IMP + "bell-heavy-003", -13, 0),
    # wrong meaning struck out, right meaning lands
    (S["answer"]["s"] + .02, SW + "9", -16, 0), (mid("narr3", .42), RPG + "book-place1", -16, 0), (mid("narr3", .8), ST + "10", -16, 0),
    (mid("narr4", .2), RPG + "book-place3", -15, 0), (e("narr4") + .08, JIN + "pizzi10", -18, 0),
    # the letter heads for the court, the shield clangs down
    (S["shield"]["s"], SW + "8", -15, 0), (mid("narr5", .3) + .1, ST + "08", -18, -.2), (mid("narr5", .3) + .62, IMP + "plate-heavy-000", -13, 0),
    (mid("narr5", .62), RPG + "book-place2", -17, 0), (s("narr6") - .1, RPG + "book-flip1", -15, .2), (mid("narr6", .53), K + "confirmation-001", -19, .2),
    # two raps of the gavel, then the warning about Vietnam without music
    (S["tip"]["s"] + .08, IMP + "wood-heavy-000", -11, 0), (S["tip"]["s"] + .33, IMP + "wood-heavy-000", -13, 0), (mid("narr7", .8), JIN + "pizzi08", -20, 0),
    (s("narr8") - .1, IMP + "soft-heavy-002", -10, 0), (e("narr8") + .08, "kevin-rimshot-bah-dum", -11, 0),
    (S["rewrite"]["s"], SW + "7", -16, 0),
    *[(mid("linh3", u) + k * .085 + (k * 7 % 5) * .009, K + f"click-00{k * 3 % 5 + 1}", -25 + (k * 5 % 3), .1) for u in (0, .4, .58, .78) for k in range(6)],
    (e("linh3") + .1, SW + "6", -14, .3), (e("linh3") + .22, K + "confirmation-001", -16, .2),
    (S["cliff"]["s"] + .3, K + "confirmation-002", -16, 0), (mid("boss2", .55), ST + "10", -20, 0), (s("linh4") - .1, POP, -16, .2),
    (e("linh4") + .04, K + "question-003", -16, .2), (s("narr10") - .1, IMP + "wood-medium-002", -15, 0), (e("narr10") + .1, "kevin-rimshot-kdum-keesh", -11, 0),
]
