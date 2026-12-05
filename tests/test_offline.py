"""Quick checks that need no FPP and no ElevenLabs.  python3 tests/test_offline.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import shoutouts as so  # noqa: E402

FACE = {"model": "Face", "parts": {
    "FaceOutline": "1-10", "Eyes-Open": "11-12", "Eyes-Closed": "13",
    "Mouth-AI": "20-25", "Mouth-E": "20-23", "Mouth-etc": "20-21", "Mouth-FV": "26", "Mouth-L": "27",
    "Mouth-MBP": "28", "Mouth-O": "29-30", "Mouth-U": "31", "Mouth-WQ": "32", "Mouth-rest": "28"}}
MODELS = {"Face": (300, 120, 3), "Glow": (1000, 30, 3), "Mono": (2000, 5, 1)}


def phonemes(text):
    t, chars, st, en = 0.0, [], [], []
    for c in text:
        chars.append(c)
        st.append(t)
        t += 0.03 if c == " " else 0.08
        en.append(t)
    segs = so.letter_segments({"characters": chars, "character_start_times_seconds": st, "character_end_times_seconds": en})
    return [p for _, _, p in segs]


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        check.failed = True


check.failed = False

# Letters to mouth shapes
check("merry -> MBP E etc E", phonemes("merry") == ["MBP", "E", "etc", "E"])
check("her -> etc E", phonemes("her") == ["etc", "E"])
check("snow -> etc O", phonemes("snow") == ["etc", "O"])
check("make: silent e", phonemes("make") == ["MBP", "AI", "etc"])
check("the: e spoken", phonemes("the") == ["etc", "E"])
check("phone -> FV O etc", phonemes("phone") == ["FV", "O", "etc"])
check("night: silent gh", phonemes("night") == ["etc", "AI", "etc"])
check("numbers give a shape", set(phonemes("2026")) == {"etc"})

# Smoothing: no one-frame flickers
R = so.REST
check("single-frame shape absorbed", so.smooth([0, 0, 0, 5, 0, 0]) == [0] * 6)
check("single-frame rest absorbed", so.smooth([1, 1, R, 1, 1]) == [1] * 5)
check("real pauses kept", so.smooth([1, 1, R, R, R, 1]) == [1, 1, R, R, R, 1])

# Mouth track from audio: silent audio -> rest everywhere
silent = so.array.array("h", [0]) * (so.RATE // 2)
check("silence -> rest", set(so.mouth_track({"characters": list("hi"), "character_start_times_seconds": [0, .1],
                                              "character_end_times_seconds": [.1, .2]}, silent)) == {R})

# Loudness: quiet voice raised, peaks limited
import math
quiet = so.array.array("h", [int(1000 * math.sin(i / 7)) for i in range(so.RATE)])
loud = so.process_audio(quiet.tobytes() if sys.byteorder == "little" else quiet.tobytes(), -16, 400, 500)
check("lead/tail padding", len(loud) == so.RATE + int(so.RATE * .4) + int(so.RATE * .5))
check("raised and limited", 4000 < max(loud) <= 32767 * 0.97 + 1)

# Rendering: dark mode, leave mode, glow, 1-channel props, missing models
cfg = dict(so.DEFAULTS, faces=so.clean_faces([FACE]), colors=dict(so.DEFAULTS["colors"]), blink=False)
frames, sparse, size = so.render_frames(cfg, MODELS, 5000, [0] * 40 + [5] * 40, "x")
check("dark: full frames", sparse is None and len(frames[0]) == 5000)
mid = frames[20]
check("dark: nothing outside the face", all(v == 0 for i, v in enumerate(frames[40]) if not 300 <= i < 420))
check("mouth AI lit (node 20 red)", mid[300 + 19 * 3:300 + 19 * 3 + 3] == bytes([255, 0, 0]))
check("fades in", max(frames[0]) < 40)

cfg2 = dict(cfg, restOfShow="leave", glowModels=["Glow", "Mono"], glowLevel=50, glowColor="#ff8000")
frames, sparse, size = so.render_frames(cfg2, MODELS, 5000, [0] * 40, "x")
check("leave: sparse ranges are the props", sparse == [(300, 120), (1000, 30), (2000, 5)])
check("leave: frames carry only those", len(frames[0]) == 155)
f = frames[20]
check("glow colour at 50%", f[120:123] == bytes([128, 64, 0]))
check("1-channel prop glows", f[150] == 128)

try:
    so.render_frames(dict(cfg, faces=so.clean_faces([dict(FACE, model="Gone")])), MODELS, 5000, [0], "x")
    check("missing model reported", False)
except so.Problem as e:
    check("missing model reported", "Gone" in str(e))

# FSEQ round trip, dark and sparse
with tempfile.TemporaryDirectory() as d:
    for label, sp, fr in (("dark", None, [bytes([i % 256]) * 5000 for i in range(700)]),
                          ("sparse", [(300, 120), (1000, 30)], [bytes([7]) * 150] * 3)):
        p = os.path.join(d, "t.fseq")
        so.write_fseq(p, fr, 5000, sp)
        step, ch, rsp, back = so.read_fseq(p)
        check("fseq %s round trip" % label, step == 25 and back == fr and rsp == (sp or []))

# Settings are checked
c = so.clean_config({"perBreak": 99, "levelDb": "x", "colors": {"mouth": "red", "eyes": "#00FF00"},
                     "restOfShow": "weird", "nonsense": 1, "playlists": "notalist"}, so.load_config())
check("settings clamped", c["perBreak"] == 10 and c["levelDb"] == -16 and c["colors"]["mouth"] == "#ff0000"
      and c["colors"]["eyes"] == "#00FF00" and c["restOfShow"] == "dark" and "nonsense" not in c and c["playlists"] == [])

sys.exit(1 if check.failed else 0)
