#!/usr/bin/env python3
"""Shout Outs for FPP.

Queues spoken shout-outs that play between songs, with a singing face (or
several) mouthing the words. ElevenLabs makes the voice and tells us when each
letter is spoken; this program turns that into mouth shapes, writes an FPP
sequence (.fseq) for the faces, and puts sequence and voice into the running
playlist after the current song with FPP's "Insert Playlist After Current".

Python 3 standard library only. Run as:
  shoutouts.py run            the background program (started by postStart.sh)
  shoutouts.py api <verb>     one request from the plugin page (JSON on stdin)

Nothing here is specific to one show: faces, models, colours and timing all
come from the settings saved on the plugin page.
"""

import array
import base64
import bisect
import contextlib
import fcntl
import hashlib
import json
import math
import os
import random
import re
import shutil
import signal
import struct
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import wave
import zlib

PLUGIN = "fpp-plugin-ShoutOuts"
MEDIA = os.environ.get("MEDIADIR") or "/home/fpp/media"
DATA = os.path.join(MEDIA, "plugindata", PLUGIN)
CLIPS = os.path.join(DATA, "clips")
CONFIG_FILE = os.path.join(MEDIA, "config", "plugin.%s.json" % PLUGIN)
KEY_FILE = os.path.join(DATA, "elevenlabsKey")
QUEUE_FILE = os.path.join(DATA, "queue.json")
STATUS_FILE = os.path.join(DATA, "status.json")
LOCK_FILE = os.path.join(DATA, "lock")
PID_FILE = os.path.join(DATA, "daemon.pid")
MUSIC_DIR = os.path.join(MEDIA, "music")
SEQ_DIR = os.path.join(MEDIA, "sequences")
PLAYLIST_DIR = os.path.join(MEDIA, "playlists")
FPP_API = os.environ.get("SHOUTOUTS_FPP_API", "http://127.0.0.1/api")
EL_API = os.environ.get("SHOUTOUTS_EL_API", "https://api.elevenlabs.io")
TG_API = os.environ.get("SHOUTOUTS_TG_API", "https://api.telegram.org")
CLAUDE_API = os.environ.get("SHOUTOUTS_CLAUDE_API", "https://api.anthropic.com")
CLAUDE_KEY_FILE = os.path.join(DATA, "anthropicKey")
DRAFTS_FILE = os.path.join(DATA, "drafts.json")
# Models offered for writing shout-outs; Claude Opus 5.5 is the default.
CLAUDE_MODELS = [
    ("claude-opus-5-5", "Claude Opus 5.5"),
    ("claude-sonnet-5-5", "Claude Sonnet 5.5"),
    ("claude-haiku-5-5", "Claude Haiku 5.5"),
]
# Models that take server-side refusal fallbacks ("default" routing).
CLAUDE_FALLBACK_MODELS = {"claude-opus-5-5", "claude-sonnet-5-5"}
TG_TOKEN_FILE = os.path.join(DATA, "telegramToken")
TG_STATE_FILE = os.path.join(DATA, "telegram.json")
STATUS_LOCK = threading.Lock()   # status.json is written by more than one thread

PLAYLIST = "Shout Outs"          # the playlist this plugin rewrites before each break
PREFIX = "ShoutOut-"             # its files in FPP's music and sequences folders
RATE = 24000                     # ElevenLabs pcm_24000: 16-bit mono
STEP_MS = 25                     # 40 frames a second
MAX_TEXT = 1000
HISTORY_KEEP = 100
LOG_KEEP = 60

PHONEMES = ["AI", "E", "etc", "FV", "L", "MBP", "O", "U", "WQ", "rest"]
REST = PHONEMES.index("rest")

# xLights face definition attributes this plugin uses, by part.
FACE_PARTS = {
    "outline": ["FaceOutline"],
    "outline2": ["FaceOutline2"],
    "eyesOpen": ["Eyes-Open", "Eyes-Open2", "Eyes-Open3"],
    "eyesClosed": ["Eyes-Closed", "Eyes-Closed2", "Eyes-Closed3"],
}
for _p in PHONEMES:
    FACE_PARTS["mouth-" + _p] = ["Mouth-" + _p, "Mouth-" + _p + "2"]

DEFAULTS = {
    "armed": False,              # play queued shout-outs between songs
    "voiceId": "",
    "voiceName": "",
    "modelId": "eleven_multilingual_v2",
    "stability": 0.5,
    "similarity": 0.75,
    "style": 0.0,
    "speed": 1.0,
    "levelDb": -16,              # voice loudness (RMS, dBFS); songs are usually -12 to -9
    "pronounce": [],             # [{word, say}]: respellings sent to ElevenLabs in place of the word
    "faces": [],                 # [{model, xlModel, faceName, parts{}, layout{}}]
    "colors": {"outline": "#00ff00", "outline2": "#804040", "eyes": "#ffffff", "mouth": "#ff0000"},
    "brightness": 100,
    "blink": True,
    "syncMs": 0,                 # + moves the mouth later than the voice
    "leadMs": 400,               # face fades in before the voice starts
    "tailMs": 500,
    "restOfShow": "dark",        # "dark": everything else off; "leave": untouched
    "glowModels": [],
    "glowColor": "#ffffff",
    "glowLevel": 15,
    "perBreak": 1,
    "everySongs": 1,
    "playlists": [],             # empty: any playlist
    "skipWords": "psa",          # not right after items with these words in their name
    "aiModel": "claude-opus-5-5",  # Claude model that writes shout-outs from an instruction
    "aiShowName": "",            # the show's name, for the writer
    "aiSpeaker": "a singing Christmas tree",  # who says the shout-outs
    "aiStyle": "",               # extra notes on tone and wording
    "tgPlain": "exact",          # a plain Telegram message: "exact" words, or "write" (Claude writes it)
    "tgChats": [],               # Telegram chats allowed to send shout-outs: [{id, name}]
    "tgNotify": True,            # tell those chats when a shout-out plays
}

COLOR_KEYS = ("outline", "outline2", "eyes", "mouth")


# --------------------------------------------------------------------------
# Files

def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(value, f, indent=1)
    os.replace(tmp, path)


def write_bytes(path, data):
    tmp = path + ".tmp%d" % os.getpid()
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


@contextlib.contextmanager
def locked():
    os.makedirs(DATA, exist_ok=True)
    with open(LOCK_FILE, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def load_config():
    cfg = json.loads(json.dumps(DEFAULTS))
    raw = read_json(CONFIG_FILE, {})
    if isinstance(raw, dict):
        for k, v in raw.items():
            if k in cfg:
                cfg[k] = v
    if not isinstance(cfg["colors"], dict):
        cfg["colors"] = dict(DEFAULTS["colors"])
    for k in COLOR_KEYS:
        cfg["colors"].setdefault(k, DEFAULTS["colors"][k])
    return cfg


def clamp(v, lo, hi, default):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    if math.isnan(v):
        return default
    return max(lo, min(hi, v))


HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def clean_config(new, old):
    """Merge settings from the page into the saved ones, checking each."""
    cfg = dict(old)
    for k, v in (new or {}).items():
        if k not in DEFAULTS:
            continue
        if k in ("armed", "blink", "tgNotify"):
            cfg[k] = bool(v)
        elif k in ("voiceId", "voiceName", "modelId", "skipWords", "aiShowName", "aiSpeaker"):
            cfg[k] = str(v)[:200]
        elif k == "aiStyle":
            cfg[k] = str(v)[:1000]
        elif k == "aiModel":
            cfg[k] = v if v in dict(CLAUDE_MODELS) else DEFAULTS[k]
        elif k == "tgPlain":
            cfg[k] = "write" if v == "write" else "exact"
        elif k == "stability" or k == "similarity" or k == "style":
            cfg[k] = clamp(v, 0, 1, DEFAULTS[k])
        elif k == "speed":
            cfg[k] = clamp(v, 0.7, 1.2, 1.0)
        elif k == "levelDb":
            cfg[k] = int(clamp(v, -30, -8, -16))
        elif k == "brightness":
            cfg[k] = int(clamp(v, 1, 100, 100))
        elif k == "glowLevel":
            cfg[k] = int(clamp(v, 0, 100, 15))
        elif k == "syncMs":
            cfg[k] = int(clamp(v, -500, 500, 0))
        elif k in ("leadMs", "tailMs"):
            cfg[k] = int(clamp(v, 0, 3000, DEFAULTS[k]))
        elif k == "perBreak":
            cfg[k] = int(clamp(v, 1, 10, 1))
        elif k == "everySongs":
            cfg[k] = int(clamp(v, 1, 20, 1))
        elif k == "restOfShow":
            cfg[k] = "leave" if v == "leave" else "dark"
        elif k in ("playlists", "glowModels"):
            cfg[k] = [str(x)[:200] for x in (v if isinstance(v, list) else [])][:200]
        elif k == "glowColor":
            cfg[k] = v if isinstance(v, str) and HEX.match(v) else DEFAULTS[k]
        elif k == "colors":
            colors = dict(old.get("colors") or DEFAULTS["colors"])
            for ck in COLOR_KEYS:
                cv = (v or {}).get(ck) if isinstance(v, dict) else None
                if isinstance(cv, str) and HEX.match(cv):
                    colors[ck] = cv
            cfg[k] = colors
        elif k == "faces":
            cfg[k] = clean_faces(v)
        elif k == "pronounce":
            rules = []
            for r in v if isinstance(v, list) else []:
                if isinstance(r, dict):
                    word = re.sub(r"\s+", " ", str(r.get("word") or "")).strip()[:60]
                    say = re.sub(r"\s+", " ", str(r.get("say") or "")).strip()[:120]
                    if word and say:
                        rules.append({"word": word, "say": say})
            cfg[k] = rules[:300]
        elif k == "tgChats":
            chats = []
            for c in v if isinstance(v, list) else []:
                try:
                    chats.append({"id": int(c["id"]), "name": str(c.get("name", ""))[:100]})
                except (KeyError, TypeError, ValueError):
                    pass
            cfg[k] = chats[:50]
    return cfg


def clean_faces(faces):
    out = []
    for f in faces if isinstance(faces, list) else []:
        if not isinstance(f, dict) or not f.get("model"):
            continue
        parts = {}
        for key, attrs in FACE_PARTS.items():
            for a in attrs:
                val = (f.get("parts") or {}).get(a)
                if isinstance(val, str) and re.fullmatch(r"[0-9,\-\s]*", val):
                    parts[a] = val[:4000]
        layout = None
        lay = f.get("layout")
        if isinstance(lay, dict) and isinstance(lay.get("nodes"), list):
            nodes = []
            for n in lay["nodes"][:20000]:
                if isinstance(n, list) and len(n) == 3 and all(isinstance(x, (int, float)) for x in n):
                    nodes.append([int(n[0]), float(n[1]), float(n[2])])
            layout = {"w": clamp(lay.get("w"), 1, 100000, 1), "h": clamp(lay.get("h"), 1, 100000, 1), "nodes": nodes}
        out.append({
            "model": str(f["model"])[:200],
            "xlModel": str(f.get("xlModel", ""))[:200],
            "faceName": str(f.get("faceName", ""))[:200],
            "parts": parts,
            "layout": layout,
        })
    return out[:20]


def read_key():
    try:
        with open(KEY_FILE) as f:
            return f.read().strip()
    except OSError:
        return ""


def load_queue():
    q = read_json(QUEUE_FILE, {})
    if not isinstance(q, dict):
        q = {}
    q.setdefault("queue", [])
    q.setdefault("history", [])
    q.setdefault("requests", [])
    return q


def save_queue(q):
    write_json(QUEUE_FILE, q)


def log(msg):
    line = time.strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    with STATUS_LOCK:
        st = read_json(STATUS_FILE, {})
        if not isinstance(st, dict):
            st = {}
        st["log"] = (st.get("log") or [])[-(LOG_KEEP - 1):] + [line]
        write_json(STATUS_FILE, st)


def new_id():
    return time.strftime("%Y%m%d-%H%M%S-") + hashlib.sha1(os.urandom(8)).hexdigest()[:4]


# --------------------------------------------------------------------------
# ElevenLabs

class Problem(Exception):
    pass


def el_message(e):
    try:
        body = json.loads(e.read().decode("utf-8", "replace"))
    except Exception:
        body = None
    detail = body.get("detail") if isinstance(body, dict) else None
    text = ""
    if isinstance(detail, dict):
        text = str(detail.get("message") or detail.get("status") or "")
    elif isinstance(detail, list):
        text = "; ".join(str(d.get("msg", d)) if isinstance(d, dict) else str(d) for d in detail)
    elif isinstance(detail, str):
        text = detail
    if e.code == 401:
        return "ElevenLabs didn't accept the API key. " + text
    if e.code == 429:
        return "ElevenLabs is busy or your plan's characters are used up. " + text
    return ("ElevenLabs said no (%d). " % e.code) + text


def el_request(path, key, method="GET", body=None, query=None, timeout=30):
    if not key:
        raise Problem("Add your ElevenLabs API key under Settings first.")
    url = EL_API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("xi-api-key", key)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8") or "null")
    except urllib.error.HTTPError as e:
        raise Problem(el_message(e).strip())
    except (urllib.error.URLError, OSError) as e:
        raise Problem("Couldn't reach ElevenLabs (%s). Is the player on the internet?" % getattr(e, "reason", e))


def el_voices(key):
    voices, token = [], None
    for _ in range(10):
        q = {"page_size": 100}
        if token:
            q["next_page_token"] = token
        r = el_request("/v2/voices", key, query=q)
        for v in r.get("voices") or []:
            labels = v.get("labels") or {}
            voices.append({
                "id": v.get("voice_id"), "name": v.get("name"),
                "category": v.get("category"),
                "about": ", ".join(str(x) for x in (labels.get("gender"), labels.get("accent"), labels.get("age"), labels.get("descriptive") or labels.get("description")) if x),
                "preview": v.get("preview_url"),
            })
        token = r.get("next_page_token")
        if not r.get("has_more") or not token:
            break
    return [v for v in voices if v["id"]]


def el_models(key):
    r = el_request("/v1/models", key)
    return [{"id": m.get("model_id"), "name": m.get("name"), "max": m.get("maximum_text_length_per_request")}
            for m in (r or []) if m.get("can_do_text_to_speech")]


def el_usage(key):
    r = el_request("/v1/user/subscription", key)
    return {"used": r.get("character_count"), "limit": r.get("character_limit"),
            "tier": r.get("tier"), "resets": r.get("next_character_count_reset_unix")}


def apply_pronunciations(text, cfg):
    """Swap in the respellings from the Voice page ("Diffenderfer" -> "Diff-en-der-fer").
    Whole words, any capitalisation; longer entries first so "St. Nick" wins over "St."."""
    rules = sorted(cfg.get("pronounce") or [], key=lambda r: -len(r["word"]))
    if not rules:
        return text
    pattern = re.compile("|".join(r"(?<!\w)%s(?!\w)" % re.escape(r["word"]) for r in rules), re.IGNORECASE)
    say = {r["word"].lower(): r["say"] for r in rules}
    return pattern.sub(lambda m: say.get(m.group(0).lower(), m.group(0)), text)


def el_speak(key, text, voice_id, cfg):
    model = cfg["modelId"] or DEFAULTS["modelId"]
    stability = cfg["stability"]
    if model.startswith("eleven_v3"):
        stability = min((0.0, 0.5, 1.0), key=lambda x: abs(x - stability))   # v3's three settings
    body = {
        "text": text,
        "model_id": model,
        "voice_settings": {
            "stability": stability, "similarity_boost": cfg["similarity"],
            "style": cfg["style"], "use_speaker_boost": True, "speed": cfg["speed"],
        },
    }
    if model.startswith("eleven_flash"):
        body["apply_text_normalization"] = "on"   # off by default on Flash: numbers read as digits
    r = el_request("/v1/text-to-speech/%s/with-timestamps" % urllib.parse.quote(voice_id, safe=""),
                   key, "POST", body, {"output_format": "pcm_24000"}, timeout=120)
    audio = base64.b64decode((r or {}).get("audio_base64") or "")
    align = r.get("normalized_alignment") or r.get("alignment") or {}
    if len(audio) < RATE // 10:
        raise Problem("ElevenLabs sent back no audio.")
    return audio, align


# --------------------------------------------------------------------------
# Lip sync: letters -> mouth shapes (the Preston Blair set xLights faces use)

VOWELS = set("aeiouy")
DIGRAPHS = {
    "th": "etc", "sh": "etc", "ch": "etc", "ck": "etc", "ng": "etc", "ph": "FV",
    "wh": "WQ", "qu": "WQ", "ee": "E", "ea": "E", "ie": "E", "ey": "E", "ei": "E",
    "oo": "U", "ew": "U", "ou": "O", "ow": "O", "au": "O", "aw": "O", "oi": "WQ",
    "oy": "WQ", "ai": "AI", "ay": "AI", "er": "E", "ir": "E", "ur": "E",
}
SINGLE = {
    "a": "AI", "e": "E", "i": "AI", "o": "O", "u": "U", "w": "WQ", "q": "WQ",
    "m": "MBP", "b": "MBP", "p": "MBP", "f": "FV", "v": "FV", "l": "L",
}


def plain(c):
    return (unicodedata.normalize("NFKD", c)[:1] or c).lower()


def word_segments(letters):
    """letters: [(char, start, end)] of one word -> [[start, end, phoneme]]."""
    low = [plain(c) for c, _, _ in letters]
    n, out, i = len(low), [], 0
    while i < n:
        c = low[i]
        pair = c + (low[i + 1] if i + 1 < n else "")
        start = letters[i][1]
        if c == "'":
            j, ph = i + 1, None
        elif pair == "gh" and i > 0:
            j, ph = i + 2, None                     # night, though
        elif c == "e" and i == n - 1 and n >= 4 and low[i - 1] not in VOWELS:
            j, ph = i + 1, None                     # silent final e: make, home
        elif i > 0 and c == low[i - 1] and c not in VOWELS:
            j, ph = i + 1, None                     # double consonants: merry
        elif pair in DIGRAPHS and not (pair[1] == "r" and i + 2 < n and (low[i + 2] in VOWELS or low[i + 2] == "r")):
            j, ph = i + 2, DIGRAPHS[pair]           # (but merry, very: e then r)
        elif c == "y":
            j, ph = i + 1, ("etc" if i == 0 else "E")
        else:
            j, ph = i + 1, SINGLE.get(c, "etc")
        end = letters[j - 1][2]
        if ph is None:
            if out:
                out[-1][1] = end
        elif out and out[-1][2] == ph:
            out[-1][1] = end
        else:
            out.append([start, end, ph])
        i = j
    return out


def letter_segments(align):
    chars = align.get("characters") or []
    starts = align.get("character_start_times_seconds") or []
    ends = align.get("character_end_times_seconds") or []
    n = min(len(chars), len(starts), len(ends))
    segs, word = [], []

    def flush():
        if word:
            segs.extend(word_segments(word))
            word.clear()

    for i in range(n):
        c = str(chars[i])
        s, e = float(starts[i]), float(ends[i])
        if c.isalpha() or (c == "'" and word):
            word.append((c, s, e))
        elif c.isdigit():
            flush()
            segs.append([s, e, "etc"])
        else:
            flush()
    flush()
    segs.sort(key=lambda x: x[0])
    return segs


def pcm_samples(raw):
    a = array.array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def envelope(samples, n_frames):
    per = RATE * STEP_MS // 1000
    env = []
    for f in range(n_frames):
        chunk = samples[f * per:(f + 1) * per]
        env.append(math.sqrt(sum(x * x for x in chunk) / len(chunk)) if len(chunk) else 0.0)
    return env


def smooth(track, min_frames=2):
    runs = []
    for v in track:
        if runs and runs[-1][0] == v:
            runs[-1][1] += 1
        else:
            runs.append([v, 1])
    for i, r in enumerate(runs):
        if r[1] >= min_frames or i == 0:
            continue
        prev = runs[i - 1][0]
        nxt = runs[i + 1][0] if i + 1 < len(runs) else None
        if r[0] == REST:
            if nxt is not None and nxt != REST:
                r[0] = prev                         # no one-frame blinks of a closed mouth
        elif prev != REST:
            r[0] = prev
        elif nxt is not None:
            r[0] = nxt
    out = []
    for v, n in runs:
        out.extend([v] * n)
    return out


def mouth_track(align, samples):
    """One phoneme index per STEP_MS frame of the raw voice."""
    n_frames = max(1, math.ceil(len(samples) / (RATE * STEP_MS / 1000)))
    segs = letter_segments(align)
    starts = [s[0] for s in segs]
    env = envelope(samples, n_frames)
    loud_sorted = sorted(env)
    ref = loud_sorted[int(len(loud_sorted) * 0.9)] if loud_sorted else 0
    quiet = max(ref * 0.12, 120)
    track, last, last_t = [], None, -1.0
    for f in range(n_frames):
        t = (f + 0.5) * STEP_MS / 1000
        k = bisect.bisect_right(starts, t) - 1
        ph = segs[k][2] if k >= 0 and segs[k][0] <= t < segs[k][1] else None
        if env[f] < quiet:
            track.append(REST)
            continue
        if not segs:
            # No letter timings came back: open the mouth by how loud the voice is.
            level = env[f] / ref if ref else 0
            track.append(PHONEMES.index("etc" if level < 0.35 else "E" if level < 0.6 else ("AI" if f // 6 % 2 else "O")))
            continue
        if ph is None:
            ph = last if (last and t - last_t < 0.12) else "etc"
        else:
            last, last_t = ph, t
        track.append(PHONEMES.index(ph))
    return smooth(track)


# --------------------------------------------------------------------------
# Audio

def process_audio(raw, level_db, lead_ms, tail_ms):
    """Raise the voice to level_db (RMS), soft-limit peaks, pad, -> 16-bit samples."""
    a = pcm_samples(raw)
    per = RATE // 50
    loud = []
    for i in range(0, len(a), per):
        chunk = a[i:i + per]
        if len(chunk):
            loud.append(sum(x * x for x in chunk) / len(chunk))
    top = max(loud) if loud else 0
    speech = [m for m in loud if m > top * 0.02] or [1.0]
    rms = math.sqrt(sum(speech) / len(speech))
    target = 32767 * 10 ** (level_db / 20)
    gain = max(0.25, min(10.0, target / rms)) if rms > 0 else 1.0
    knee, ceil = 0.55, 0.97
    table = array.array("h", [0]) * 65536
    for x in range(-32768, 32768):
        y = x * gain / 32767
        ay = abs(y)
        if ay > knee:
            ay = knee + (ceil - knee) * math.tanh((ay - knee) / (ceil - knee))
        table[x + 32768] = int(round(math.copysign(ay, y) * 32767))
    out = array.array("h", [0]) * int(RATE * lead_ms / 1000)
    out.extend(table[x + 32768] for x in a)
    out.extend(array.array("h", [0]) * int(RATE * tail_ms / 1000))
    return out


def write_wav(path, samples):
    if sys.byteorder == "big":
        samples = array.array("h", samples)
        samples.byteswap()
    tmp = path + ".tmp%d" % os.getpid()
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())
    os.replace(tmp, path)


def audio_key(cfg):
    return hashlib.sha1(("%s|%s|%s|v1" % (cfg["levelDb"], cfg["leadMs"], cfg["tailMs"])).encode()).hexdigest()[:8]


def processed_wav(item, cfg):
    """The voice as it plays, made from the saved ElevenLabs audio (cached)."""
    key = audio_key(cfg)
    path = os.path.join(CLIPS, "%s.%s.wav" % (item["id"], key))
    if not os.path.exists(path):
        with open(os.path.join(CLIPS, item["id"] + ".pcm"), "rb") as f:
            raw = f.read()
        for old in os.listdir(CLIPS):
            if old.startswith(item["id"] + ".") and old.endswith(".wav"):
                os.remove(os.path.join(CLIPS, old))
        write_wav(path, process_audio(raw, cfg["levelDb"], cfg["leadMs"], cfg["tailMs"]))
    with wave.open(path, "rb") as w:
        seconds = w.getnframes() / float(w.getframerate())
    return path, seconds


# --------------------------------------------------------------------------
# FPP

def fpp(path, method="GET", body=None, timeout=5):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(FPP_API + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", "replace")
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def fpp_command(command, *args):
    return fpp("/command", "POST", {"command": command, "args": [str(a) for a in args]})


def fpp_models():
    """{name: (first channel, 0-based), channel count, channels per node)}"""
    out = {}
    for m in fpp("/models") or []:
        try:
            out[m["Name"]] = (int(m["StartChannel"]) - 1, int(m["ChannelCount"]),
                              int(m.get("ChannelCountPerNode") or 3))
        except (KeyError, TypeError, ValueError):
            pass
    return out


def fpp_channel_total(models):
    total = 0
    try:
        ranges = str(fpp("/system/info").get("channelRanges") or "")
        for part in ranges.split(","):
            if "-" in part:
                total = max(total, int(part.split("-")[1]) + 1)
    except Exception:
        pass
    for start, count, _ in models.values():
        total = max(total, start + count)
    return total


# --------------------------------------------------------------------------
# Faces -> channels

def parse_nodes(spec):
    out = []
    for part in str(spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                a, b = (int(x) for x in part.split("-", 1))
                out.extend(range(min(a, b), max(a, b) + 1))
            else:
                out.append(int(part))
        except ValueError:
            pass
    return [n for n in out if n > 0]


def hex_rgb(h, scale=1.0):
    h = h if isinstance(h, str) and HEX.match(h) else "#ffffff"
    return tuple(int(round(int(h[i:i + 2], 16) * scale)) for i in (1, 3, 5))


def node_bytes(rgb, cpn):
    if cpn == 1:
        return bytes([max(rgb)])
    if cpn >= 3:
        return bytes(rgb) + bytes(cpn - 3)
    return bytes(rgb[:cpn])


class FaceRenderer:
    """Draws every configured face onto a full channel buffer."""

    def __init__(self, cfg, models):
        self.cfg = cfg
        self.faces = []
        missing = []
        for face in cfg["faces"]:
            m = models.get(face["model"])
            if not m:
                missing.append(face["model"])
                continue
            start, count, cpn = m
            nodes_max = count // max(cpn, 1)
            parts = {}
            for key, attrs in FACE_PARTS.items():
                nodes = []
                for a in attrs:
                    nodes.extend(parse_nodes(face["parts"].get(a)))
                parts[key] = sorted({start + (n - 1) * cpn for n in nodes if n <= nodes_max})
            self.faces.append((parts, cpn))
        self.missing = missing
        self.glow = []
        if cfg["glowLevel"] > 0:
            for name in cfg["glowModels"]:
                if name in models and not any(name == f["model"] for f in cfg["faces"]):
                    self.glow.append(models[name])

    def ranges(self, models):
        """Channel ranges this renderer touches (for 'leave the rest' mode)."""
        rs = []
        for face in self.cfg["faces"]:
            if face["model"] in models:
                s, c, _ = models[face["model"]]
                rs.append((s, c))
        rs.extend((s, c) for s, c, _ in self.glow)
        rs.sort()
        merged = []
        for s, c in rs:
            if merged and s <= merged[-1][0] + merged[-1][1]:
                end = max(merged[-1][0] + merged[-1][1], s + c)
                merged[-1] = (merged[-1][0], end - merged[-1][0])
            else:
                merged.append((s, c))
        return merged

    def draw(self, buf, mouth, eyes_closed, level):
        c = self.cfg["colors"]
        k = level * self.cfg["brightness"] / 100.0
        if self.glow:
            g = hex_rgb(self.cfg["glowColor"], k * self.cfg["glowLevel"] / 100.0)
            for start, count, cpn in self.glow:
                pat = node_bytes(g, cpn)
                buf[start:start + count] = (pat * (count // len(pat) + 1))[:count]
        for parts, cpn in self.faces:
            for key, color in (("outline", c["outline"]), ("outline2", c["outline2"])):
                self.paint(buf, parts[key], node_bytes(hex_rgb(color, k), cpn))
            eyes = parts["eyesClosed"] if (eyes_closed and parts["eyesClosed"]) else parts["eyesOpen"]
            self.paint(buf, eyes, node_bytes(hex_rgb(c["eyes"], k), cpn))
            self.paint(buf, parts["mouth-" + PHONEMES[mouth]], node_bytes(hex_rgb(c["mouth"], k), cpn))

    @staticmethod
    def paint(buf, offsets, value):
        n = len(value)
        for o in offsets:
            buf[o:o + n] = value


def blink_frames(seed, n_frames):
    rnd = random.Random(seed)
    out = set()
    t = rnd.uniform(1.0, 2.5)
    while True:
        f = int(t * 1000 / STEP_MS)
        if f >= n_frames:
            return out
        out.update(range(f, f + max(1, 120 // STEP_MS)))
        t += rnd.uniform(2.5, 5.5)


def render_frames(cfg, models, total_channels, mouth, seed):
    """mouth: one phoneme index per frame -> (frames, sparse ranges or None)."""
    faces = FaceRenderer(cfg, models)
    if not faces.faces:
        if faces.missing:
            raise Problem("FPP has no model called %s. Check the faces under Settings." % ", ".join(faces.missing))
        raise Problem("No singing face is set up yet (Settings, Singing faces).")
    n = len(mouth)
    sparse = faces.ranges(models) if cfg["restOfShow"] == "leave" else None
    size = max(total_channels, max(s + c for s, c in faces.ranges(models)))
    fade = max(1, min(n // 3, int(max(cfg["leadMs"], 200) / STEP_MS)))
    blinks = blink_frames(seed, n) if cfg["blink"] else set()
    cache, frames = {}, []
    for f in range(n):
        level = min(1.0, (f + 1) / fade, (n - f) / fade)
        key = (mouth[f], f in blinks, round(level * 16))
        if key not in cache:
            buf = bytearray(size)
            faces.draw(buf, key[0], key[1], key[2] / 16.0)
            cache[key] = bytes(b"".join(bytes(buf[s:s + c]) for s, c in sparse)) if sparse else bytes(buf)
        frames.append(cache[key])
    return frames, sparse, size


def write_fseq(path, frames, channel_count, sparse=None, step_ms=STEP_MS):
    """FSEQ v2, zlib-compressed blocks (FPP reads these natively)."""
    nframes = len(frames)
    per_block = max(8, -(-nframes // 240))
    blocks = []
    for i in range(0, nframes, per_block):
        blocks.append((i, zlib.compress(b"".join(frames[i:i + per_block]), 3)))
    sparse = sparse or []
    header_len = 32 + len(blocks) * 8 + len(sparse) * 6
    offset = (header_len + 3) // 4 * 4
    data_channels = sum(c for _, c in sparse) if sparse else channel_count
    h = bytearray(offset)
    h[0:4] = b"PSEQ"
    struct.pack_into("<H", h, 4, offset)
    h[6], h[7] = 0, 2
    struct.pack_into("<H", h, 8, header_len)
    struct.pack_into("<I", h, 10, data_channels)
    struct.pack_into("<I", h, 14, nframes)
    h[18] = step_ms
    h[20] = ((len(blocks) >> 4) & 0xF0) | 2
    h[21] = len(blocks) & 0xFF
    h[22] = len(sparse)
    struct.pack_into("<Q", h, 24, int(time.time() * 1000000))
    pos = 32
    for first, data in blocks:
        struct.pack_into("<II", h, pos, first, len(data))
        pos += 8
    for s, c in sparse:
        h[pos:pos + 3] = s.to_bytes(3, "little")
        h[pos + 3:pos + 6] = c.to_bytes(3, "little")
        pos += 6
    write_bytes(path, bytes(h) + b"".join(d for _, d in blocks))


def read_fseq(path):
    """For tests: -> (step, channel count, sparse ranges, [frame bytes])."""
    with open(path, "rb") as f:
        d = f.read()
    assert d[:4] == b"PSEQ" and d[7] == 2
    offset = struct.unpack_from("<H", d, 4)[0]
    chans, nframes = struct.unpack_from("<II", d, 10)
    step, comp = d[18], d[20] & 0x0F
    nb = ((d[20] & 0xF0) << 4) | d[21]
    pos, blocks = 32, []
    for _ in range(nb):
        blocks.append(struct.unpack_from("<II", d, pos))
        pos += 8
    sparse = []
    for _ in range(d[22]):
        sparse.append((int.from_bytes(d[pos:pos + 3], "little"), int.from_bytes(d[pos + 3:pos + 6], "little")))
        pos += 6
    frames, at = [], offset
    for first, length in blocks:
        if not length:                      # unused block slots
            continue
        if comp == 2:
            raw = zlib.decompress(d[at:at + length])
        elif comp == 1:                     # zstd, as xLights writes (Python 3.14+ only)
            from compression import zstd
            raw = zstd.decompress(d[at:at + length])
        else:
            raw = d[at:at + length]
        at += length
        for i in range(len(raw) // chans):
            frames.append(raw[i * chans:(i + 1) * chans])
    return step, chans, sparse, frames[:nframes]


# --------------------------------------------------------------------------
# Making and staging shout-outs

def make_shoutout(text, voice_id, voice_name, cfg):
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if not text:
        raise Problem("Type what the tree should say.")
    if len(text) > MAX_TEXT:
        raise Problem("That's %d characters; keep it under %d." % (len(text), MAX_TEXT))
    if not voice_id:
        voice_id, voice_name = cfg["voiceId"], cfg["voiceName"]
    if not voice_id:
        raise Problem("Pick a voice under Settings first.")
    item = {
        "id": new_id(), "text": text, "voiceId": voice_id, "voiceName": voice_name or "",
        "created": int(time.time()), "chars": len(text), "state": "queued", "hold": False,
    }
    make_voice(item, cfg)
    return item


def make_voice(item, cfg):
    """(Re)make a shout-out's voice and mouth: ElevenLabs speaks the text with
    the current respellings, model and voice settings."""
    spoken = apply_pronunciations(item["text"], cfg)
    raw, align = el_speak(read_key(), spoken, item["voiceId"], cfg)
    samples = pcm_samples(raw)
    track = mouth_track(align, samples)
    os.makedirs(CLIPS, exist_ok=True)
    for old in os.listdir(CLIPS):                       # cached processed audio of an older take
        if old.startswith(item["id"] + ".") and old.endswith(".wav"):
            os.remove(os.path.join(CLIPS, old))
    write_bytes(os.path.join(CLIPS, item["id"] + ".pcm"), raw)
    write_json(os.path.join(CLIPS, item["id"] + ".align.json"), align)
    item.update(seconds=round(len(samples) / RATE, 2), track="".join(str(v) for v in track),
                modelId=cfg["modelId"], takes=item.get("takes", 0) + 1)
    if spoken != item["text"]:
        item["spoken"] = spoken
    else:
        item.pop("spoken", None)


def full_track(item, cfg, n_frames):
    """The mouth for the whole clip: lead-in, voice (shifted by syncMs), tail."""
    voice = [int(c) for c in item.get("track", "")]
    shift = int(round((cfg["leadMs"] + cfg["syncMs"]) / STEP_MS))
    out = [REST] * n_frames
    for i, v in enumerate(voice):
        j = i + shift
        if 0 <= j < n_frames:
            out[j] = v
    return out


def stage(items, cfg):
    """Write each shout-out's voice and sequence into FPP's folders, and the
    playlist that plays them. Returns the playlist's entries."""
    models = fpp_models()
    total = fpp_channel_total(models)
    entries = []
    for item in items:
        wav, seconds = processed_wav(item, cfg)
        n_frames = max(1, math.ceil(seconds * 1000 / STEP_MS))
        frames, sparse, size = render_frames(cfg, models, total, full_track(item, cfg, n_frames), item["id"])
        name = PREFIX + item["id"]
        tmp = os.path.join(MUSIC_DIR, name + ".wav.tmp")
        shutil.copyfile(wav, tmp)
        os.replace(tmp, os.path.join(MUSIC_DIR, name + ".wav"))
        write_fseq(os.path.join(SEQ_DIR, name + ".fseq"), frames, size, sparse)
        entries.append({
            "type": "both", "enabled": 1, "playOnce": 0,
            "sequenceName": name + ".fseq", "mediaName": name + ".wav",
            "videoOut": "--Default--", "timecode": "Default", "duration": round(n_frames * STEP_MS / 1000, 3),
        })
    write_playlist(entries)
    return entries


def write_playlist(entries):
    total = sum(e.get("duration", 0) for e in entries)
    write_json(os.path.join(PLAYLIST_DIR, PLAYLIST + ".json"), {
        "name": PLAYLIST, "version": 3, "repeat": 0, "loopCount": 0, "random": 0, "empty": not entries,
        "desc": "Made by the Shout Outs plugin before each break. Edits here are overwritten.",
        "leadIn": [], "mainPlaylist": entries, "leadOut": [],
        "playlistInfo": {"total_duration": total, "total_items": len(entries)},
    })


def stage_test(cfg):
    """All the mouth shapes, one a second, to check a face on the real lights."""
    models = fpp_models()
    per = 1000 // STEP_MS
    shapes = [REST] + [i for i in range(len(PHONEMES)) if i != REST] + [REST]
    track = [s for s in shapes for _ in range(per)]
    frames, sparse, size = render_frames(cfg, models, fpp_channel_total(models), track, "test")
    name = PREFIX + "mouth-shapes"
    write_fseq(os.path.join(SEQ_DIR, name + ".fseq"), frames, size, sparse)
    write_playlist([{"type": "sequence", "enabled": 1, "playOnce": 0, "sequenceName": name + ".fseq",
                     "duration": len(track) * STEP_MS / 1000}])


def unstage(ids, playing=""):
    for i in ids:
        for path in (os.path.join(MUSIC_DIR, PREFIX + i + ".wav"), os.path.join(SEQ_DIR, PREFIX + i + ".fseq")):
            if os.path.basename(path) != playing:
                with contextlib.suppress(OSError):
                    os.remove(path)


def forget_clip(item_id):
    with contextlib.suppress(OSError):
        for f in os.listdir(CLIPS):
            if f.startswith(item_id + "."):
                os.remove(os.path.join(CLIPS, f))


# --------------------------------------------------------------------------
# The background program

class Player:
    def __init__(self):
        self.pending = None      # {"after": song key, "ids": [...]}: inserted, not started yet
        self.active = None       # {"ids": [...], "seen": set()}: our playlist is playing
        self.song = None         # key of the song playing now
        self.played = -1.0
        self.songs_since = 10 ** 6
        self.fpp_ok = True
        self.state = {}
        self.stop = False

    def tick(self):
        cfg = load_config()
        try:
            st = fpp("/fppd/status", timeout=3)
            if not self.fpp_ok:
                log("FPP answers again.")
            self.fpp_ok = True
        except Exception as e:
            if self.fpp_ok:
                log("Can't reach FPP: %s" % e)
            self.fpp_ok = False
            self.publish(cfg, None)
            return
        pl = st.get("current_playlist") or {}
        name = pl.get("playlist") or ""
        status = st.get("status_name") or ""
        seq = st.get("current_sequence") or ""
        song = st.get("current_song") or ""
        try:
            remaining = float(st.get("seconds_remaining") or 0)
            played = float(st.get("seconds_played") or 0)
        except ValueError:
            remaining, played = 0.0, 0.0
        running = status in ("playing", "paused", "stopping gracefully", "stopping gracefully after loop")
        key = "%s|%s|%s|%s" % (name, pl.get("index"), seq, song) if running else ""

        with locked():
            q = load_queue()
            self.handle_requests(q, cfg, running, name, key)

            if running and name == PLAYLIST:
                if self.pending:
                    self.active = {"ids": self.pending["ids"], "seen": set()}
                    self.pending = None
                if self.active:
                    m = re.match(re.escape(PREFIX) + r"(.+)\.fseq$", seq)
                    if m and m.group(1) in self.active["ids"]:
                        sid = m.group(1)
                        if sid not in self.active["seen"]:
                            self.active["seen"].add(sid)
                            for it in q["queue"]:
                                if it["id"] == sid:
                                    it["state"] = "playing"
                                    log("Playing: %s" % short(it["text"]))
                                    tg_notify(cfg, "\u25B6\uFE0F Playing now: " + it["text"])
            else:
                if self.active:
                    self.finish_active(q, seq)
                new_song = running and (key != self.song or played + 2 < self.played)
                if new_song:
                    self.songs_since += 1
                if (self.pending and time.time() - self.pending["t"] > 4
                        and (not running or key != self.pending["after"])):
                    self.lose_pending(q, "something else took this break (a viewer request or another plugin)"
                                      if running else "the show stopped first")
                self.song = key
                self.played = played
                if (running and status == "playing" and not self.pending and cfg["armed"]
                        and self.allowed(cfg, name, seq, song, remaining)):
                    self.insert(q, cfg, key)
            save_queue(q)
        self.publish(cfg, st)

    @staticmethod
    def allowed_playlist(cfg, name):
        return not cfg["playlists"] or name in cfg["playlists"]

    def allowed(self, cfg, name, seq, song, remaining):
        if not self.allowed_playlist(cfg, name) or remaining < 3:
            return False
        if self.songs_since < cfg["everySongs"]:
            return False
        words = [w.strip().lower() for w in re.split(r"[,\n]", cfg["skipWords"] or "") if w.strip()]
        here = (seq + " " + song).lower()
        return not any(w in here for w in words)

    def ready(self, q, cfg):
        return [it for it in q["queue"] if it.get("state") == "queued" and not it.get("hold")][:cfg["perBreak"]]

    def insert(self, q, cfg, key):
        batch = self.ready(q, cfg)
        if not batch:
            return
        try:
            stage(batch, cfg)
            fpp_command("Insert Playlist After Current", PLAYLIST, -1, -1, "false")
        except Exception as e:
            log("Couldn't line up the next shout-out: %s" % e)
            for it in batch:
                it["state"], it["error"] = "failed", str(e)
            return
        for it in batch:
            it["state"] = "next"
            it.pop("error", None)
        self.pending = {"after": key, "ids": [it["id"] for it in batch], "t": time.time()}
        log("Up after this song: %s" % ", ".join(short(it["text"]) for it in batch))

    def lose_pending(self, q, why):
        ids = self.pending["ids"]
        for it in q["queue"]:
            if it["id"] in ids and it["state"] == "next":
                it["state"] = "queued"
        unstage(ids)
        self.pending = None
        log("The shout-out didn't play: %s. It'll try after the next song." % why)

    def finish_active(self, q, playing):
        done = self.active["seen"]
        keep = []
        for it in q["queue"]:
            if it["id"] in done:
                it["state"] = "played"
                it["played"] = int(time.time())
                it.pop("playNow", None)
                q["history"].insert(0, it)
            else:
                if it["id"] in self.active["ids"]:
                    it["state"] = "queued"
                keep.append(it)
        q["queue"] = keep
        for old in q["history"][HISTORY_KEEP:]:
            forget_clip(old["id"])
        q["history"] = q["history"][:HISTORY_KEEP]
        unstage(self.active["ids"], playing)
        if done:
            self.songs_since = 0
        self.active = None

    def handle_requests(self, q, cfg, running, name, key):
        reqs, q["requests"] = q["requests"], []
        for r in reqs:
            what = r.get("do")
            try:
                if what == "test":
                    if running:
                        raise Problem("the show is playing; try again when FPP is idle")
                    stage_test(cfg)
                    fpp_command("Start Playlist", PLAYLIST, "false", "false")
                    log("Showing every mouth shape on the faces (11 seconds).")
                elif what == "playNow":
                    ids = [r.get("id")]
                    if self.pending:
                        ids += [i for i in self.pending["ids"] if i not in ids]
                    batch = [it for i in ids for it in q["queue"] if it["id"] == i]
                    if not batch:
                        continue
                    if running and name == PLAYLIST:
                        # A break is playing: this one goes first in the next.
                        q["queue"].remove(batch[0])
                        q["queue"].insert(0, batch[0])
                        batch[0]["hold"] = False
                        log("A shout-out is playing; this one plays at the next break.")
                        continue
                    stage(batch, cfg)
                    if running:
                        fpp_command("Insert Playlist Immediate", PLAYLIST, -1, -1, "false")
                    else:
                        fpp_command("Start Playlist", PLAYLIST, "false", "false")
                    for it in batch:
                        it["state"] = "next"
                    self.pending = {"after": key, "ids": [it["id"] for it in batch], "t": time.time()}
                    log("Playing now: %s" % short(batch[0]["text"]))
                elif what == "cancel":
                    if self.pending and r.get("id") in self.pending["ids"]:
                        # The insert can't be taken back; point it at an empty playlist.
                        self.pending["ids"].remove(r.get("id"))
                        rest = [it for i in self.pending["ids"] for it in q["queue"] if it["id"] == i]
                        stage(rest, cfg) if rest else write_playlist([])
                        unstage([r.get("id")])
                        if not rest:
                            self.pending = None
                        log("Took it out of the coming break.")
            except Exception as e:
                log("Couldn't do that: %s" % e)

    def publish(self, cfg, st):
        with STATUS_LOCK:
            self._publish(cfg, st)

    def _publish(self, cfg, st):
        s = read_json(STATUS_FILE, {})
        if not isinstance(s, dict):
            s = {}
        s.update({
            "time": int(time.time()), "pid": os.getpid(), "fpp": self.fpp_ok,
            "player": None if st is None else {
                "status": st.get("status_name"), "playlist": (st.get("current_playlist") or {}).get("playlist"),
                "sequence": st.get("current_sequence"), "song": st.get("current_song"),
                "remaining": st.get("seconds_remaining"),
            },
            "pending": bool(self.pending), "active": bool(self.active),
            "songsSince": min(self.songs_since, 999),
        })
        write_json(STATUS_FILE, s)

    def run(self):
        os.makedirs(CLIPS, exist_ok=True)
        with open(PID_FILE, "w") as f:
            f.write(str(os.getpid()))
        signal.signal(signal.SIGTERM, lambda *_: setattr(self, "stop", True))
        log("Shout Outs started.")
        threading.Thread(target=TelegramBot().run, name="telegram", daemon=True).start()
        with locked():
            q = load_queue()
            for it in q["queue"]:
                if it.get("state") in ("next", "playing"):
                    it["state"] = "queued"
            save_queue(q)
        while not self.stop:
            try:
                self.tick()
            except Exception as e:
                log("Error: %r" % e)
            for _ in range(5):
                if self.stop:
                    break
                time.sleep(0.1)
        with contextlib.suppress(OSError):
            os.remove(PID_FILE)


def short(text, n=50):
    return text if len(text) <= n else text[: n - 1] + "…"


# --------------------------------------------------------------------------
# Claude: write a shout-out from an instruction ("welcome the Johnson family
# and thank them"). One request to the Messages API. Raw HTTPS on purpose:
# the plugin is standard-library Python so it installs on any FPP player,
# including 32-bit Raspberry Pis, without compiled packages.

CLAUDE_VERSION = "2026-10-21"
CLAUDE_SYSTEM = """You write short spoken shout-outs for a holiday light show. {speaker} at the show says your words out loud, through the show's speakers and radio station, between songs, while its lit-up mouth moves along. A text-to-speech voice reads exactly what you write.

The show's owner gives you an instruction, such as "welcome the Johnson family and thank them for coming". Write the words to say.

- Keep it to one or two short sentences, about 15 to 35 words, unless the instruction asks for longer or shorter. Short shout-outs keep the show moving.
- Write it to be heard, not read: plain spoken words, with no emojis, hashtags, stage directions, sound effects in brackets, or quotation marks around the whole thing.
- Instructions are often typed quickly on a phone: fix obvious typos in ordinary words, but keep people's names as the owner spelled them. Don't invent details about people (ages, hometowns, what they did) that the instruction doesn't give.
- Warm, upbeat and family-friendly: something kids in the car would enjoy hearing.{extra}"""
CLAUDE_SCHEMA = {
    "type": "object",
    "properties": {"text": {"type": "string", "description": "The exact words to be spoken."}},
    "required": ["text"],
    "additionalProperties": False,
}


def read_claude_key():
    try:
        with open(CLAUDE_KEY_FILE) as f:
            return f.read().strip()
    except OSError:
        return ""


def claude_request(key, method, path, body=None, beta=None, timeout=120):
    if not key:
        raise Problem("Add your Claude API key under AI writer first.")
    req = urllib.request.Request(CLAUDE_API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header("x-api-key", key)
    req.add_header("anthropic-version", CLAUDE_VERSION)
    req.add_header("content-type", "application/json")
    if beta:
        req.add_header("anthropic-beta", beta)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode("utf-8")).get("error") or {}
            except Exception:
                err = {}
            message = str(err.get("message") or "")
            if e.code in (429, 500, 529) and attempt < 2:     # busy: wait and try again
                time.sleep(2 * (attempt + 1))
                continue
            if e.code == 401:
                raise Problem("Claude didn't accept the API key. Make a new one at platform.claude.com.")
            if e.code == 403:
                raise Problem("That Claude API key isn't allowed to do this. " + message)
            if e.code == 429:
                raise Problem("Claude is busy or your account hit its limit; try again in a minute. " + message)
            if e.code in (500, 529):
                raise Problem("Claude is overloaded right now; try again in a minute.")
            raise Problem(("Claude said no (%d). " % e.code) + message)
        except (urllib.error.URLError, OSError) as e:
            raise Problem("Couldn't reach Claude (%s). Is the player on the internet?" % getattr(e, "reason", e))


def claude_write(instruction, cfg, previous=None):
    """Turn an instruction into the words to speak. Returns the text."""
    instruction = re.sub(r"\s+", " ", str(instruction or "")).strip()
    if not instruction:
        raise Problem("Say what the shout-out should do, e.g. \"welcome the Johnson family and thank them\".")
    if len(instruction) > MAX_TEXT:
        raise Problem("Keep the instruction under %d characters." % MAX_TEXT)
    extra = ""
    if cfg.get("aiShowName"):
        extra += "\n- The show is called %s." % cfg["aiShowName"].strip()
    if cfg.get("aiStyle"):
        extra += "\n- From the owner: %s" % cfg["aiStyle"].strip()
    speaker = (cfg.get("aiSpeaker") or DEFAULTS["aiSpeaker"]).strip()
    system = CLAUDE_SYSTEM.format(speaker=speaker[:1].upper() + speaker[1:], extra=extra)
    content = instruction
    if previous:
        content += "\n\nWrite a different version from this one: %s" % previous
    model = cfg.get("aiModel") or DEFAULTS["aiModel"]
    body = {
        "model": model,
        "max_tokens": 16000,
        "system": system,
        "messages": [{"role": "user", "content": content}],
        "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": CLAUDE_SCHEMA}},
    }
    beta = None
    if model in CLAUDE_FALLBACK_MODELS:
        body["fallbacks"] = "default"          # a declined request is retried on another model
        beta = "server-side-fallback-2026-07-01"
    r = claude_request(read_claude_key(), "POST", "/v1/messages", body, beta)
    stop = r.get("stop_reason")
    if stop == "refusal":
        raise Problem("Claude wouldn't write that one. Try wording the instruction differently.")
    if stop == "max_tokens":
        raise Problem("Claude ran out of room writing it. Try a shorter instruction.")
    raw = "".join(b.get("text", "") for b in r.get("content") or [] if b.get("type") == "text")
    try:
        text = str(json.loads(raw).get("text") or "")
    except (ValueError, AttributeError):
        text = raw
    text = re.sub(r"\s+", " ", text).strip().strip('"“”').strip()
    if not text:
        raise Problem("Claude sent back nothing to say. Try again.")
    return text[:MAX_TEXT]


def save_draft(instruction, text):
    with locked():
        d = read_json(DRAFTS_FILE, {})
        d = {k: v for k, v in (d if isinstance(d, dict) else {}).items() if v.get("t", 0) > time.time() - 86400}
        did = hashlib.sha1(os.urandom(8)).hexdigest()[:10]
        d[did] = {"instruction": instruction, "text": text, "t": time.time()}
        write_json(DRAFTS_FILE, d)
    return did


def get_draft(did):
    d = read_json(DRAFTS_FILE, {})
    return d.get(did) if isinstance(d, dict) else None


def set_draft(did, **changes):
    with locked():
        d = read_json(DRAFTS_FILE, {})
        if isinstance(d, dict) and did in d:
            d[did].update(changes)
            write_json(DRAFTS_FILE, d)


# --------------------------------------------------------------------------
# Telegram: queue shout-outs from a phone. The bot is polled from here
# (getUpdates), so nothing on the player's network has to be opened up. Only
# chats paired with a one-time code from the plugin page can use it, since
# every shout-out spends ElevenLabs characters.

TG_PAIR_FILE = os.path.join(DATA, "telegramPair.json")
TG_HELP_EXACT = ("Send me any message and I'll queue it as a shout-out, word for word: the singing faces "
                 "say it in the next gap between songs.\n\n"
                 "/write <what it should say>  Claude writes it for you, e.g. /write welcome the Johnson "
                 "family and thank them for coming\n")
TG_HELP_WRITE = ("Tell me what a shout-out should do (\"welcome the Johnson family and thank them for "
                 "coming\") and Claude writes it. You get a draft to queue, redo or throw away.\n\n"
                 "/say <words>  queue these exact words instead\n")
TG_HELP = ("/queue  what's waiting\n"
           "/status  what the show is doing\n"
           "/on  play shout-outs between songs\n"
           "/off  stop playing them (they stay queued)\n"
           "/voices  pick the voice\n"
           "/help  this list")
TG_COMMANDS = [
    {"command": "write", "description": "Claude writes a shout-out from your instruction"},
    {"command": "say", "description": "Queue these exact words"},
    {"command": "queue", "description": "What's waiting to play"},
    {"command": "status", "description": "What the show is doing"},
    {"command": "on", "description": "Play shout-outs between songs"},
    {"command": "off", "description": "Stop playing them (they stay queued)"},
    {"command": "voices", "description": "Pick the voice"},
    {"command": "help", "description": "How this works"},
]


class TgError(Exception):
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


def read_tg_token():
    try:
        with open(TG_TOKEN_FILE) as f:
            return f.read().strip()
    except OSError:
        return ""


def tg_call(token, method, payload=None, timeout=15):
    req = urllib.request.Request("%s/bot%s/%s" % (TG_API, token, method),
                                 data=json.dumps(payload or {}).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            answer = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            text = json.loads(e.read().decode("utf-8")).get("description", "")
        except Exception:
            text = ""
        raise TgError(e.code, text or "HTTP %d" % e.code)
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise TgError(0, "Couldn't reach Telegram (%s)" % getattr(e, "reason", e))
    if not answer.get("ok"):
        raise TgError(answer.get("error_code", 0), answer.get("description", "Telegram said no"))
    return answer.get("result")


def tg_token_id(token):
    return hashlib.sha1(token.encode()).hexdigest()[:12]


def tg_notify(cfg, text):
    """Message every paired chat, off the show's thread so it never holds it up."""
    token = read_tg_token()
    if not (token and cfg.get("tgNotify") and cfg.get("tgChats")):
        return

    def send():
        for c in cfg["tgChats"]:
            with contextlib.suppress(Exception):
                tg_call(token, "sendMessage", {"chat_id": c["id"], "text": text})
    threading.Thread(target=send, daemon=True).start()


def tg_help(cfg):
    return (TG_HELP_WRITE if cfg.get("tgPlain") == "write" else TG_HELP_EXACT) + TG_HELP


def tg_chat_name(chat):
    name = chat.get("title") or " ".join(x for x in (chat.get("first_name"), chat.get("last_name")) if x)
    if not name and chat.get("username"):
        name = "@" + chat["username"]
    return name or str(chat.get("id"))


class TelegramBot:
    def __init__(self):
        self.token = None
        self.voice_names = {}

    # -- plumbing --
    def state(self):
        st = read_json(TG_STATE_FILE, {})
        return st if isinstance(st, dict) else {}

    def save_state(self, **changes):
        st = self.state()
        st.update(changes)
        write_json(TG_STATE_FILE, st)

    def set_error(self, text):
        if self.state().get("error") != text:
            self.save_state(error=text)
            if text:
                log("Telegram: " + text)

    def send(self, cid, text, keyboard=None, reply_to=None):
        payload = {"chat_id": cid, "text": text, "disable_web_page_preview": True}
        if keyboard is not None:
            payload["reply_markup"] = {"inline_keyboard": keyboard}
        if reply_to:
            payload["reply_parameters"] = {"message_id": reply_to, "allow_sending_without_reply": True}
        return (tg_call(self.token, "sendMessage", payload) or {}).get("message_id")

    def edit(self, cid, mid, text, keyboard=None):
        payload = {"chat_id": cid, "message_id": mid, "text": text, "disable_web_page_preview": True,
                   "reply_markup": {"inline_keyboard": keyboard or []}}
        with contextlib.suppress(TgError):
            tg_call(self.token, "editMessageText", payload)

    def run(self):
        wait = 0
        while True:
            token = read_tg_token()
            if not token:
                self.token = None
                time.sleep(3)
                continue
            try:
                if token != self.token:
                    self.start(token)
                st = self.state()
                updates = tg_call(token, "getUpdates", {
                    "offset": st.get("offset", 0), "timeout": 20,
                    "allowed_updates": ["message", "callback_query"]}, timeout=35)
                for u in updates or []:
                    self.save_state(offset=u["update_id"] + 1)
                    try:
                        self.handle(u)
                    except Exception as e:
                        log("Telegram: couldn't handle a message: %r" % e)
                self.set_error(None)
                wait = 0
            except TgError as e:
                if e.code in (401, 404):
                    why = "Telegram didn't accept the bot token. Paste it again from @BotFather."
                elif e.code == 409:
                    why = ("Something else is reading this bot's messages (another program or plugin using "
                           "the same bot). Make a separate bot for Shout Outs with @BotFather.")
                else:
                    why = str(e)
                self.set_error(why)
                self.token = None if e.code in (401, 404) else self.token
                wait = min(60, wait * 2 or 5)
                time.sleep(wait)
            except Exception as e:
                log("Telegram: %r" % e)
                time.sleep(10)

    def start(self, token):
        me = tg_call(token, "getMe")
        self.token = token
        st = self.state()
        if st.get("tokenId") != tg_token_id(token):
            st = {"tokenId": tg_token_id(token), "offset": 0}
        st.update(bot=me.get("username"), botName=me.get("first_name"), error=None)
        write_json(TG_STATE_FILE, st)
        with contextlib.suppress(TgError):
            tg_call(token, "setMyCommands", {"commands": TG_COMMANDS})
        log("Telegram: @%s is listening for shout-outs." % me.get("username"))

    # -- messages --
    def handle(self, u):
        if "callback_query" in u:
            return self.button(u["callback_query"])
        m = u.get("message") or {}
        chat = m.get("chat") or {}
        cid = chat.get("id")
        if cid is None:
            return
        text = (m.get("text") or "").strip()
        cfg = load_config()
        paired = any(c["id"] == cid for c in cfg["tgChats"])
        first = text.split()[0] if text else ""
        word = first.split("@")[0].lower()
        args = text[len(first):].strip()
        code = args if word == "/start" else (text if re.fullmatch(r"\d{6}", text) else "")
        if code and not paired:
            return self.pair(cid, chat, code)
        if not paired:
            self.send(cid, "Hi! I take shout-outs for a light show, but only from its owner. If that's you, "
                           "open Shout Outs in FPP, go to Telegram, press \"Pair a chat\" and send me the code it shows.")
            return
        if not text:
            self.send(cid, "Send me the shout-out as a text message.")
        elif word in ("/start", "/help"):
            self.send(cid, tg_help(cfg))
        elif word == "/write":
            self.write(cid, args, m.get("message_id"))
        elif word == "/say":
            if args:
                self.shoutout(cid, args, m.get("message_id"))
            else:
                self.send(cid, "Put the words after /say, e.g. /say Merry Christmas to the Johnson family!")
        elif word == "/queue":
            self.queue(cid)
        elif word == "/status":
            self.status(cid)
        elif word in ("/on", "/off"):
            api("saveConfig", {"config": {"armed": word == "/on"}})
            self.send(cid, "Shout-outs are ON: they play in the gaps between songs." if word == "/on"
                      else "Shout-outs are OFF. Queued ones wait (Play now still works).")
        elif word == "/voices":
            self.voices(cid)
        elif word.startswith("/"):
            self.send(cid, "I don't know that one.\n\n" + tg_help(cfg))
        elif cfg.get("tgPlain") == "write":
            self.write(cid, text, m.get("message_id"))
        else:
            self.shoutout(cid, text, m.get("message_id"))

    def pair(self, cid, chat, code):
        with locked():
            p = read_json(TG_PAIR_FILE, {})
            good = isinstance(p, dict) and p.get("code") == code and p.get("expires", 0) > time.time()
            if good:
                with contextlib.suppress(OSError):
                    os.remove(TG_PAIR_FILE)
                cfg = load_config()
                chats = [c for c in cfg["tgChats"] if c["id"] != cid] + [{"id": cid, "name": tg_chat_name(chat)}]
                write_json(CONFIG_FILE, clean_config({"tgChats": chats}, cfg))
            elif isinstance(p, dict) and p.get("code"):
                p["tries"] = p.get("tries", 0) + 1
                if p["tries"] >= 5:
                    with contextlib.suppress(OSError):
                        os.remove(TG_PAIR_FILE)
                else:
                    write_json(TG_PAIR_FILE, p)
        if good:
            log("Telegram: paired with %s." % tg_chat_name(chat))
            self.send(cid, "Paired! You can send shout-outs from this chat now.\n\n" + tg_help(load_config()))
        else:
            self.send(cid, "That code isn't right or has run out. Make a new one on the Shout Outs page in FPP.")

    @staticmethod
    def item_keyboard(item):
        sid = item["id"]
        return [[{"text": "▶ Play now", "callback_data": "p:" + sid},
                 {"text": "Release" if item.get("hold") else "Hold", "callback_data": "h:" + sid},
                 {"text": "\U0001F5D1 Remove", "callback_data": "r:" + sid}],
                [{"text": "\U0001F501 Redo voice", "callback_data": "n:" + sid}]]

    def shoutout(self, cid, text, reply_to=None, mid=None):
        if mid:
            self.edit(cid, mid, "\U0001F399 Making the voice\u2026")
        else:
            mid = self.send(cid, "\U0001F399 Making the voice\u2026", reply_to=reply_to)
        try:
            item = api("create", {"text": text})["item"]
        except Problem as e:
            self.edit(cid, mid, "⚠️ " + str(e))
            return
        q = load_queue()["queue"]
        ahead = [i for i in q if i["id"] != item["id"] and i.get("state") in ("queued", "next") and not i.get("hold")]
        where = "next up" if not ahead else "#%d in line" % (len(ahead) + 1)
        note = "" if load_config()["armed"] else ("\n\nShout-outs are off, so it waits until you send /on "
                                                  "(or press Play now).")
        self.edit(cid, mid, "✅ Queued, %s (%s s):\n«%s»%s" % (where, item["seconds"], item["text"], note),
                  self.item_keyboard(item))

    @staticmethod
    def draft_keyboard(did):
        return [[{"text": "\u2705 Queue it", "callback_data": "q:" + did},
                 {"text": "\U0001F504 Another", "callback_data": "g:" + did},
                 {"text": "\u2715 Discard", "callback_data": "x:" + did}]]

    def write(self, cid, instruction, reply_to):
        if not instruction:
            self.send(cid, "Say what the shout-out should do, e.g. /write welcome the Johnson family and "
                           "thank them for coming")
            return
        mid = self.send(cid, "\u270D\uFE0F Writing\u2026", reply_to=reply_to)
        try:
            text = claude_write(instruction, load_config())
        except Problem as e:
            self.edit(cid, mid, "\u26A0\uFE0F " + str(e))
            return
        did = save_draft(instruction, text)
        self.edit(cid, mid, "Draft:\n\u00AB%s\u00BB" % text, self.draft_keyboard(did))

    def queue(self, cid):
        q = load_queue()["queue"]
        if not q:
            self.send(cid, "Nothing queued. Send me a message to add one.")
            return
        names = {"queued": "waiting", "next": "plays after this song", "playing": "playing now", "failed": "problem"}
        lines, rows = [], []
        for n, it in enumerate(q[:10], 1):
            state = "held" if it.get("hold") and it.get("state") == "queued" else names.get(it.get("state"), it.get("state"))
            lines.append("%d. «%s» (%s)" % (n, short(it["text"], 80), state))
            rows.append([{"text": "▶ %d" % n, "callback_data": "p:" + it["id"]},
                         {"text": ("Release %d" if it.get("hold") else "Hold %d") % n, "callback_data": "h:" + it["id"]},
                         {"text": "\U0001F5D1 %d" % n, "callback_data": "r:" + it["id"]}])
        more = "\n…and %d more" % (len(q) - 10) if len(q) > 10 else ""
        self.send(cid, "Queue:\n" + "\n".join(lines) + more, rows)

    def status(self, cid):
        cfg = load_config()
        st = read_json(STATUS_FILE, {})
        p = (st or {}).get("player") or {}
        q = load_queue()["queue"]
        lines = ["Shout-outs are %s." % ("ON" if cfg["armed"] else "OFF")]
        if not daemon_running() or not st.get("fpp", True):
            lines.append("Can't see the player right now.")
        elif p.get("status") in (None, "", "idle"):
            lines.append("The show isn't playing.")
        else:
            now = p.get("song") or p.get("sequence") or "?"
            lines.append("Playing: %s (%s s left), playlist %s." % (re.sub(r"\.[A-Za-z0-9]{2,4}$", "", now),
                                                                  p.get("remaining", "?"), p.get("playlist") or "?"))
        waiting = [i for i in q if i.get("state") in ("queued", "next") and not i.get("hold")]
        lines.append("%d shout-out%s waiting%s." % (len(waiting), "" if len(waiting) == 1 else "s",
                                                    (", next: «%s»" % short(waiting[0]["text"], 60)) if waiting else ""))
        self.send(cid, "\n".join(lines))

    def voices(self, cid):
        try:
            vs = el_voices(read_key())
        except Problem as e:
            self.send(cid, "⚠️ " + str(e))
            return
        vs.sort(key=lambda v: v["name"] or "")
        self.voice_names = {v["id"]: v["name"] for v in vs}
        cur = load_config()["voiceId"]
        buttons = [{"text": ("✓ " if v["id"] == cur else "") + v["name"], "callback_data": "v:" + v["id"]}
                   for v in vs[:40] if len("v:" + v["id"]) <= 64]
        rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
        self.send(cid, "Pick the voice for new shout-outs:", rows)

    def button(self, cq):
        msg = cq.get("message") or {}
        cid = (msg.get("chat") or {}).get("id")
        data = cq.get("data") or ""
        what, _, arg = data.partition(":")
        answer, alert = "", False
        cfg = load_config()
        if not any(c["id"] == cid for c in cfg["tgChats"]):
            answer, alert = "This chat isn't paired any more.", True
        else:
            try:
                answer = self.act(what, arg, cid, msg)
            except Problem as e:
                answer, alert = str(e), True
        with contextlib.suppress(TgError):
            tg_call(self.token, "answerCallbackQuery",
                    {"callback_query_id": cq.get("id"), "text": answer[:190], "show_alert": alert})

    def act(self, what, sid, cid, msg):
        mid = msg.get("message_id")
        if what in ("q", "g", "x"):
            draft = get_draft(sid)
            if not draft or not draft.get("t"):
                raise Problem("That draft was already used or has expired.")
            if what == "x":
                set_draft(sid, t=0)
                self.edit(cid, mid, "\u2715 Discarded: \u00AB%s\u00BB" % draft["text"])
                return "Discarded."
            if what == "g":
                self.edit(cid, mid, "\u270D\uFE0F Writing another\u2026")
                try:
                    text = claude_write(draft["instruction"], load_config(), previous=draft["text"])
                except Problem:
                    self.edit(cid, mid, "Draft:\n\u00AB%s\u00BB" % draft["text"], self.draft_keyboard(sid))
                    raise
                set_draft(sid, text=text)
                self.edit(cid, mid, "Draft:\n\u00AB%s\u00BB" % text, self.draft_keyboard(sid))
                return "Here's another."
            set_draft(sid, t=0)
            self.shoutout(cid, draft["text"], mid=mid)
            return "Queued."
        if what == "v":
            name = self.voice_names.get(sid) or sid
            api("saveConfig", {"config": {"voiceId": sid, "voiceName": name}})
            kb = (msg.get("reply_markup") or {}).get("inline_keyboard") or []
            for row in kb:
                for b in row:
                    b["text"] = b["text"].replace("✓ ", "")
                    if b.get("callback_data") == "v:" + sid:
                        b["text"] = "✓ " + b["text"]
            self.edit(cid, mid, "Voice for new shout-outs: %s" % name, kb)
            return "Voice set to %s." % name
        q = load_queue()
        item = next((i for i in q["queue"] if i["id"] == sid), None)
        if what == "p":
            api("playNow", {"id": sid})
            return "Playing it now. The song carries on afterwards."
        if what == "h":
            if not item:
                raise Problem("That one isn't in the queue any more.")
            api("hold", {"id": sid, "hold": not item.get("hold")})
            item["hold"] = not item.get("hold")
            self.refresh_buttons(cid, msg, item)
            return "Held: it won't play until you release it." if item["hold"] else "Released: it plays at the next break."
        if what == "n":
            api("redo", {"id": sid})
            return "New take ready. Press Play now to hear it on the show, or \u25B6 on the plugin page."
        if what == "r":
            api("remove", {"id": sid})
            self.refresh_buttons(cid, msg, None, sid)
            return "Removed."
        return ""

    def refresh_buttons(self, cid, msg, item, removed=None):
        """Bring a message's buttons up to date after Hold, Release or Remove."""
        kb = (msg.get("reply_markup") or {}).get("inline_keyboard") or []
        text = msg.get("text") or ""
        sid = item["id"] if item else removed
        if kb and all(b.get("callback_data", "").endswith(":" + sid) for row in kb for b in row):
            if item:
                kb = self.item_keyboard(item)
            else:
                kb, text = [], text + "\n\n\U0001F5D1 Removed."
        else:
            new = []
            for row in kb:
                if any(b.get("callback_data", "").endswith(":" + sid) for b in row):
                    if not item:
                        continue
                    for b in row:
                        if b.get("callback_data", "").startswith("h:"):
                            n = b["text"].split()[-1]
                            b["text"] = ("Release %s" if item.get("hold") else "Hold %s") % n
                new.append(row)
            kb = new
        self.edit(cid, msg.get("message_id"), text, kb)


# --------------------------------------------------------------------------
# Requests from the plugin page

def tg_public():
    st = read_json(TG_STATE_FILE, {})
    st = st if isinstance(st, dict) else {}
    p = read_json(TG_PAIR_FILE, {})
    pair = p.get("code") if isinstance(p, dict) and p.get("expires", 0) > time.time() else None
    return {"hasToken": bool(read_tg_token()), "bot": st.get("bot"), "botName": st.get("botName"),
            "error": st.get("error"), "pair": pair,
            "pairExpires": int(p.get("expires", 0)) if pair else None}


def daemon_running():
    try:
        pid = int(open(PID_FILE).read().strip())
        if not os.path.isdir("/proc/self"):         # not Linux (testing on a Mac)
            os.kill(pid, 0)
            return True
        return "shoutouts.py" in open("/proc/%d/cmdline" % pid).read()
    except (OSError, ValueError):
        return False


def public_item(it):
    return {k: it.get(k) for k in ("id", "text", "voiceName", "seconds", "chars", "state", "hold",
                                   "created", "played", "error", "spoken", "takes", "modelId")}


def api(verb, body):
    cfg = load_config()
    if verb == "status":
        q = load_queue()
        st = read_json(STATUS_FILE, {})
        return {"config": cfg, "hasKey": bool(read_key()), "running": daemon_running(),
                "queue": [public_item(i) for i in q["queue"]],
                "history": [public_item(i) for i in q["history"]],
                "status": st if isinstance(st, dict) else {}, "playlist": PLAYLIST,
                "telegram": tg_public(), "hasAiKey": bool(read_claude_key()),
                "aiModels": [{"id": m, "name": n} for m, n in CLAUDE_MODELS]}
    if verb == "saveConfig":
        with locked():
            cfg = clean_config(body.get("config") or {}, load_config())
            write_json(CONFIG_FILE, cfg)
        return {"config": cfg}
    if verb == "saveKey":
        key = str(body.get("key") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_\-]{10,200}", key):
            raise Problem("That doesn't look like an ElevenLabs API key.")
        usage = el_usage(key)
        os.makedirs(DATA, exist_ok=True)
        old = os.umask(0o077)
        try:
            write_bytes(KEY_FILE, key.encode())
        finally:
            os.umask(old)
        os.chmod(KEY_FILE, 0o600)
        return {"hasKey": True, "usage": usage}
    if verb == "deleteKey":
        with contextlib.suppress(OSError):
            os.remove(KEY_FILE)
        return {"hasKey": False}
    if verb == "aiSaveKey":
        key = str(body.get("key") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_\-]{20,300}", key):
            raise Problem("That doesn't look like a Claude API key (they start with sk-ant-).")
        claude_request(key, "GET", "/v1/models?limit=1", timeout=20)     # checks the key, costs nothing
        os.makedirs(DATA, exist_ok=True)
        old = os.umask(0o077)
        try:
            write_bytes(CLAUDE_KEY_FILE, key.encode())
        finally:
            os.umask(old)
        os.chmod(CLAUDE_KEY_FILE, 0o600)
        return {"hasAiKey": True}
    if verb == "aiDeleteKey":
        with contextlib.suppress(OSError):
            os.remove(CLAUDE_KEY_FILE)
        return {"hasAiKey": False}
    if verb == "aiWrite":
        return {"text": claude_write(body.get("instruction"), cfg, body.get("previous"))}
    if verb == "tgSaveToken":
        token = str(body.get("token") or "").strip()
        if not re.fullmatch(r"[0-9]{5,20}:[A-Za-z0-9_-]{20,100}", token):
            raise Problem("That doesn't look like a bot token from @BotFather (numbers, a colon, then a long code).")
        try:
            me = tg_call(token, "getMe")
        except TgError as e:
            raise Problem("Telegram didn't accept that token." if e.code in (401, 404) else str(e))
        os.makedirs(DATA, exist_ok=True)
        old = os.umask(0o077)
        try:
            write_bytes(TG_TOKEN_FILE, token.encode())
        finally:
            os.umask(old)
        os.chmod(TG_TOKEN_FILE, 0o600)
        write_json(TG_STATE_FILE, {"tokenId": tg_token_id(token), "offset": 0, "bot": me.get("username"),
                                   "botName": me.get("first_name")})
        return {"bot": me.get("username")}
    if verb == "tgDeleteToken":
        for f in (TG_TOKEN_FILE, TG_STATE_FILE, TG_PAIR_FILE):
            with contextlib.suppress(OSError):
                os.remove(f)
        return {}
    if verb == "tgPair":
        if not read_tg_token():
            raise Problem("Save the bot's token first.")
        code = "%06d" % random.SystemRandom().randrange(1000000)
        with locked():
            write_json(TG_PAIR_FILE, {"code": code, "expires": time.time() + 900, "tries": 0})
        return {"code": code, "bot": read_json(TG_STATE_FILE, {}).get("bot")}
    if verb == "voices":
        return {"voices": el_voices(read_key())}
    if verb == "models":
        return {"models": el_models(read_key())}
    if verb == "usage":
        return {"usage": el_usage(read_key())}
    if verb == "create":
        item = make_shoutout(body.get("text"), body.get("voiceId"), body.get("voiceName"), cfg)
        item["hold"] = bool(body.get("hold"))
        with locked():
            q = load_queue()
            q["queue"].append(item)
            save_queue(q)
        return {"item": public_item(item)}
    if verb == "redo":
        q = load_queue()
        item = next((it for it in q["queue"] if it["id"] == body.get("id")), None)
        if not item:
            raise Problem("That shout-out isn't in the queue.")
        if item.get("state") in ("next", "playing"):
            raise Problem("It's lined up to play or playing; redo it after it plays (Queue again).")
        if not item.get("voiceId"):
            item["voiceId"] = cfg["voiceId"]
        fresh = dict(item)
        make_voice(fresh, cfg)
        with locked():
            q = load_queue()
            cur = next((it for it in q["queue"] if it["id"] == fresh["id"]), None)
            if not cur:
                raise Problem("It was removed while the new take was being made.")
            for k in ("seconds", "track", "modelId", "takes", "spoken", "voiceId"):
                if k in fresh:
                    cur[k] = fresh[k]
                else:
                    cur.pop(k, None)
            save_queue(q)
        return {"item": public_item(cur)}
    if verb == "preview":
        q = load_queue()
        for it in q["queue"] + q["history"]:
            if it["id"] == body.get("id"):
                return {"id": it["id"], "track": it.get("track", ""), "stepMs": STEP_MS,
                        "leadMs": cfg["leadMs"], "syncMs": cfg["syncMs"],
                        "blinks": sorted(blink_frames(it["id"], 100000)) if cfg["blink"] else []}
        raise Problem("That shout-out is gone.")
    if verb == "samplePath":
        voice = str(body.get("voice") or "")
        if not re.fullmatch(r"[0-9A-Za-z_\-]{4,80}", voice):
            raise Problem("Unknown voice.")
        path = os.path.join(DATA, "samples", voice + ".mp3")
        if not os.path.exists(path):
            v = el_request("/v1/voices/%s" % voice, read_key())
            url = (v or {}).get("preview_url") or ""
            if not url.startswith("https://"):
                raise Problem("ElevenLabs has no sample for this voice.")
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    data = r.read(5 * 1024 * 1024)
            except Exception as e:
                raise Problem("Couldn't fetch the sample: %s" % e)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            write_bytes(path, data)
        return {"path": path}
    if verb == "audioPath":
        q = load_queue()
        for it in q["queue"] + q["history"]:
            if it["id"] == body.get("id"):
                return {"path": processed_wav(it, cfg)[0]}
        raise Problem("That shout-out is gone.")
    with locked():
        q = load_queue()
        sid = body.get("id")
        item = next((it for it in q["queue"] if it["id"] == sid), None)
        old = next((it for it in q["history"] if it["id"] == sid), None)
        if verb == "remove":
            if item:
                if item.get("state") == "playing":
                    raise Problem("It's playing right now.")
                if item.get("state") == "next":
                    q["requests"].append({"do": "cancel", "id": sid})
                q["queue"].remove(item)
                forget_clip(sid) if not old else None
            elif old:
                q["history"].remove(old)
                forget_clip(sid)
        elif verb == "hold":
            if item:
                item["hold"] = bool(body.get("hold"))
        elif verb == "move":
            if item and item.get("state") == "queued":
                i = q["queue"].index(item)
                j = max(0, min(len(q["queue"]) - 1, i + (1 if body.get("dir") == "down" else -1)))
                q["queue"][i], q["queue"][j] = q["queue"][j], q["queue"][i]
        elif verb == "again":
            if old:
                copy = dict(old, state="queued", hold=False)
                copy.pop("played", None)
                q["history"].remove(old)
                q["queue"].append(copy)
        elif verb == "playNow":
            if not daemon_running():
                raise Problem("The plugin's background program isn't running. Restart FPPD.")
            if not item:
                raise Problem("That shout-out isn't in the queue.")
            if item.get("state") == "playing":
                raise Problem("It's already playing.")
            q["requests"].append({"do": "playNow", "id": sid})
        elif verb == "test":
            if not daemon_running():
                raise Problem("The plugin's background program isn't running. Restart FPPD.")
            q["requests"].append({"do": "test"})
        elif verb == "clearHistory":
            for it in q["history"]:
                forget_clip(it["id"])
            q["history"] = []
        else:
            raise Problem("Unknown request.")
        save_queue(q)
    return {"ok": True}


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "run":
        Player().run()
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "api":
        try:
            raw = sys.stdin.read()
            body = json.loads(raw) if raw.strip() else {}
            out = api(sys.argv[2], body if isinstance(body, dict) else {})
            print(json.dumps(dict(out, ok=True)))
        except Problem as e:
            print(json.dumps({"ok": False, "message": str(e)}))
        except Exception as e:
            print(json.dumps({"ok": False, "message": "Something went wrong: %r" % e}))
        return
    print(__doc__)


if __name__ == "__main__":
    main()
