"""Music and effects for this episode. sound_mix.py runs this with s(line), e(line), mid(line, 0..1), S[scene], DUR."""

pan = e("khoa2") + 0.15        # the camera leaves the cheerful trio for the empty hall: record scratch
slam = e("carter2") + 0.1      # TERMINATED
countdown = e("narr2") + 0.1
late1, late2 = mid("narr5", 0.22) + 1.35, s("narr6") + 1.35  # the parcel stops past the deadline
due = mid("narr8", 0.41)

# None of these tracks is in episode 1 or 2; they live in this episode's own sound/ folder.
# (track, film start, film end, track offset, fade in, fade out, level dB)
MUSIC = [
    ("bgm-meatball-parade", 0.0, e("linh1") + 0.14, 0.0, 0.01, 0.02, 0),                          # frantic
    ("bgm-monkeys-spinning-monkeys", S["title"]["s"] + 0.1, pan, 0.0, 0.02, 0.02, 0),             # blissfully wrong
    ("bgm-local-forecast-elevator", pan + 0.45, slam, 1.0, 0.1, 0.03, 0),                         # awkward lift music in the empty hall
    ("bgm-bit-quest", S["quiz"]["s"] + 0.35, S["answer"]["s"] - 0.1, 0.0, 0.02, 0.35, -1),        # game show
    ("bgm-cipher", S["answer"]["s"] + 0.1, S["law"]["s"] + 0.1, 13.1, 0.05, 0.4, -1),             # explaining
    ("bgm-getting-it-done", S["law"]["s"] + 0.15, S["poster"]["s"], 0.0, 0.1, 0.4, -2),           # and putting it right
    ("bgm-jaunty-gumption", S["poster"]["s"] + 0.05, S["cliff"]["s"] + 0.2, 1.4, 0.03, 0.5, 1),   # proud
    ("bgm-bit-quest", S["cliff"]["s"] + 0.3, DUR, 0.0, 0.05, 1.2, -1),
]

SW, K, RPG, ST = "artisticdude-swishes-swish-", "kenney-interface-", "kenney-rpg-", "owlish-home-202-paper-stationery-stationery-"
IMP, JIN, PHONE, POP = "kenney-impact-impact-", "kenney-jingles-jingles-", "owlish-home-202-phone-phone2", "rubberduck-water-40-bubble-02"
SCRATCH = "record-scratch-160909-raccoonanimator-scratch-speed"
# (time, sound, peak dBFS, pan)
FX = [
    # cold open: Khoa runs in with the phone
    (0.0, IMP + "soft-heavy-001", -9, 0), (0.05, SW + "9", -13, -.4), (0.1, PHONE, -17, -.2), (0.35, PHONE, -17, -.2),
    (s("linh1") - .1, "ez-boings-bung-01", -17, .2), (e("linh1") + .12, SCRATCH, -12, 0),
    (S["title"]["s"] + .2, IMP + "wood-medium-000", -14, -.2), (S["title"]["s"] + .45, IMP + "wood-medium-002", -13, .2), (S["title"]["s"] + .75, POP, -17, -.1),
    # the order email
    (S["email"]["s"], SW + "7", -15, 0), (S["email"]["s"] + .2, K + "confirmation-002", -17, 0), (mid("carter1", .56), ST + "10", -20, 0),
    (s("linh2") - .1, POP, -16, .2), (mid("linh2", .47), POP, -17, .2), (mid("linh2", .5), JIN + "steel08", -19, .2), (mid("linh2", .63), POP, -17, .2),
    # Monday's page flips to Tuesday, boxes thud down, then the empty hall and the stamp
    (S["ship"]["s"], SW + "8", -16, 0), (S["ship"]["s"] + .5, RPG + "book-flip1", -11, -.1), (S["ship"]["s"] + 1.0, IMP + "wood-heavy-001", -15, 0),
    (s("khoa2") - .1, POP, -17, 0), (pan, SCRATCH, -12, 0), (pan + .1, SW + "9", -16, .3),
    (s("carter2") - .1, POP, -18, .3), (slam + .08, IMP + "wood-heavy-000", -8, -.2), (slam + .1, ST + "02", -18, -.2), (slam + .45, JIN + "sax07", -15, 0),
    # quiz: a tick and a tock per second, then the bell
    *[(countdown + i / 2, IMP + ("wood-light-000" if i % 2 == 0 else "wood-light-003"), -15 if i % 2 == 0 else -19, -.15 if i % 2 == 0 else .15) for i in range(10)],
    (countdown + 5, IMP + "bell-heavy-003", -13, 0),
    # wrong meaning struck out, right meaning lands
    (S["answer"]["s"] + .02, SW + "9", -16, 0), (mid("narr3", .47), RPG + "book-place1", -16, 0), (mid("narr3", .78), ST + "10", -16, 0),
    (mid("narr4", .17), RPG + "book-place3", -15, 0), (e("narr4") + .08, JIN + "steel10", -18, 0),
    # two parcels, one day late: with the clause two penalties drop, without it only a question
    (S["effect"]["s"], SW + "8", -16, 0), (late1 - 1.0, SW + "6", -20, -.1), (late1, K + "error-005", -17, 0),
    (mid("narr5", .71), IMP + "wood-heavy-001", -15, -.1), (mid("narr5", .88), IMP + "wood-heavy-001", -14, .1),
    (s("narr6") - .1, SW + "7", -17, 0), (late2, POP, -18, 0), (mid("narr6", .53), K + "question-003", -18, 0),
    # the law book lands, three steps
    (S["law"]["s"] + .02, SW + "9", -16, 0), (S["law"]["s"] + .4, RPG + "book-place2", -11, -.1),
    *[(mid("narr7", u), IMP + "wood-medium-000", -16 + i, 0) for i, u in enumerate((.31, .46))], (mid("narr7", .73), IMP + "soft-heavy-002", -11, 0),
    # zoom into the shirt: DUE becomes DUE DATE
    (S["tip"]["s"], SW + "7", -16, 0), (mid("narr8", .14), SW + "9", -14, 0), (due, IMP + "plate-heavy-000", -17, 0),
    (mid("narr8", .55), POP, -14, 0), (mid("narr8", .8), JIN + "steel10", -16, 0), (e("narr8") + .1, K + "confirmation-004", -17, 0),
    # Linh types a better answer and sends it
    (S["rewrite"]["s"], SW + "7", -16, 0),
    *[(mid("linh3", u) + k * .085 + (k * 7 % 5) * .009, K + f"click-00{k * 3 % 5 + 1}", -25 + (k * 5 % 3), .1) for u in (0, .15, .25, .56, .77) for k in range(6)],
    (e("linh3") + .1, SW + "6", -14, .3), (e("linh3") + .22, K + "confirmation-001", -16, .2),
    # the poster: three students spring up, light sweeps round, title slams
    *[(S["poster"]["s"] + d, SW + n, -15, p) for d, n, p in ((.05, "6", -.3), (.2, "8", .3), (.35, "9", 0))], (S["poster"]["s"] + .6, SW + "7", -14, 0),
    (s("khoa3") + .05, IMP + "soft-heavy-001", -10, 0), (e("khoa3") + .06, JIN + "steel08", -13, 0),
    # cliffhanger
    (S["cliff"]["s"] + .3, K + "confirmation-002", -16, 0), (mid("boss1", .2), ST + "10", -20, 0), (s("linh4") - .1, POP, -16, .2),
    (e("linh4") + .04, K + "question-003", -16, .2), (s("narr10") - .1, IMP + "wood-medium-002", -15, 0), (e("narr10") + .1, "kevin-rimshot-kdum-keesh", -11, 0),
]
