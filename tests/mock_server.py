"""A stand-in FPP player and ElevenLabs, for trying the plugin on a Mac.

  python3 tests/mock_server.py [port]      then open http://127.0.0.1:<port>/

- Serves shoutouts.php inside a bare page, and answers the plugin's API the
  way api.php does (by running shoutouts.py api <verb>).
- Pretends to be FPP: a playlist "Christmas 2026" of 25-second songs, with
  "Insert Playlist After Current", "Insert Playlist Immediate" and
  "Start Playlist" for the Shout Outs playlist, and the models in
  tests/fixtures/models.json (or two made-up faces when it's missing).
- Pretends to be ElevenLabs: macOS `say` makes the voice; the letter timings
  are spread over the speech it finds, as a rough stand-in for real ones.
Starts the plugin's background program too. Everything is kept in a temporary
media folder printed at start.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(HERE)
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
MEDIA = os.environ.get("MOCK_MEDIA") or tempfile.mkdtemp(prefix="shoutouts-media-")
for d in ("music", "sequences", "playlists", "config", "plugindata"):
    os.makedirs(os.path.join(MEDIA, d), exist_ok=True)
ENV = dict(os.environ, MEDIADIR=MEDIA, SHOUTOUTS_FPP_API="http://127.0.0.1:%d/api" % PORT,
           SHOUTOUTS_EL_API="http://127.0.0.1:%d/el" % PORT, SHOUTOUTS_TG_API="http://127.0.0.1:%d/tg" % PORT,
           SHOUTOUTS_CLAUDE_API="http://127.0.0.1:%d/claude" % PORT)
PY = sys.executable

try:
    MODELS = json.load(open(os.path.join(HERE, "fixtures", "models.json")))
    PLAYLISTS = json.load(open(os.path.join(HERE, "fixtures", "playlists.json")))
except OSError:
    MODELS = [{"Name": "Face_A", "StartChannel": 1, "ChannelCount": 900, "ChannelCountPerNode": 3},
              {"Name": "Face_B", "StartChannel": 901, "ChannelCount": 900, "ChannelCountPerNode": 3}]
    PLAYLISTS = ["Christmas 2026"]
SONGS = ["Song %d.fseq" % i for i in range(1, 6)]
SONG_S = 25.0


class Player:
    """Just enough of FPP's playlist logic: one inserted-playlist slot."""

    def __init__(self):
        self.lock = threading.Lock()
        self.stack = []          # [(name, entries, index, started, paused_at)]
        self.inserted = None
        self.immediate = False
        self.log = []

    def start_main(self):
        with self.lock:
            self.stack = [["Christmas 2026", [{"sequenceName": s, "mediaName": s.replace(".fseq", ".mp3"), "duration": SONG_S} for s in SONGS], 0, time.time(), None]]

    def ours(self):
        pl = json.load(open(os.path.join(MEDIA, "playlists", "Shout Outs.json")))
        return pl["mainPlaylist"]

    def tick(self):
        with self.lock:
            now = time.time()
            if not self.stack:
                return
            top = self.stack[-1]
            if self.inserted and self.immediate and top[4] is None:
                top[4] = now - top[3]            # pause the song
                self.push_inserted(now)
                return
            entry = top[1][top[2]]
            if top[4] is None and now - top[3] >= entry["duration"]:
                self.log.append("finished %s" % entry["sequenceName"])
                if self.inserted:
                    top[2] += 1
                    self.push_inserted(now)
                    return
                top[2] += 1
                if top[2] >= len(top[1]):
                    self.stack.pop()
                    if self.stack:
                        parent = self.stack[-1]
                        if parent[4] is not None:      # resume a paused song
                            parent[3] = now - parent[4]
                            parent[4] = None
                        elif parent[2] >= len(parent[1]):
                            parent[2] = 0
                            parent[3] = now
                        else:
                            parent[3] = now
                    return
                top[3] = now

    def push_inserted(self, now):
        entries = self.ours() if self.inserted == "Shout Outs" else []
        self.inserted, self.immediate = None, False
        if entries:
            self.stack.append(["Shout Outs", entries, 0, now, None])
            self.log.append("inserted playlist starts: %s" % [e["sequenceName"] for e in entries])

    def command(self, name, args):
        with self.lock:
            self.log.append("command %s %s" % (name, args))
            if name in ("Insert Playlist After Current", "Insert Playlist Immediate"):
                if not self.stack:
                    self.inserted = args[0]
                    self.push_inserted(time.time())
                else:
                    self.inserted = args[0]
                    self.immediate = name.endswith("Immediate")
            elif name == "Start Playlist":
                self.inserted = args[0]
                self.stack = []
                self.push_inserted(time.time())

    def status(self):
        with self.lock:
            if not self.stack:
                return {"status_name": "idle", "current_playlist": {"playlist": "", "index": "0", "count": "0"},
                        "current_sequence": "", "current_song": "", "seconds_remaining": "0", "seconds_played": "0"}
            top = self.stack[-1]
            e = top[1][min(top[2], len(top[1]) - 1)]
            played = time.time() - top[3]
            return {"status_name": "playing", "current_playlist": {"playlist": top[0], "index": str(top[2] + 1), "count": str(len(top[1]))},
                    "current_sequence": e.get("sequenceName", ""), "current_song": e.get("mediaName", ""),
                    "seconds_played": str(int(played)), "seconds_remaining": str(max(0, int(e["duration"] - played)))}


PLAYER = Player()


class FakeTelegram:
    """Telegram's Bot API, as far as the plugin uses it. /mock/tg/say and
    /mock/tg/tap play the person on the phone; /mock/tg/out shows the bot's side."""

    def __init__(self):
        self.lock = threading.Condition()
        self.updates, self.next_update = [], 1
        self.messages, self.next_mid = {}, 100
        self.out = []

    def chat(self, cid):
        return {"id": cid, "type": "private", "first_name": "Tester %d" % cid}

    def say(self, cid, text):
        with self.lock:
            self.next_mid += 1
            self.updates.append({"update_id": self.next_update, "message": {
                "message_id": self.next_mid, "chat": self.chat(cid), "text": text, "date": int(time.time())}})
            self.next_update += 1
            self.lock.notify_all()

    def tap(self, cid, mid, data):
        with self.lock:
            m = self.messages[mid]
            self.updates.append({"update_id": self.next_update, "callback_query": {
                "id": "cb%d" % self.next_update, "data": data, "from": {"id": cid},
                "message": {"message_id": mid, "chat": self.chat(cid), "text": m["text"],
                            "reply_markup": json.loads(json.dumps(m.get("reply_markup") or {}))}}})
            self.next_update += 1
            self.lock.notify_all()

    def call(self, token, method, body):
        if ":" not in token or token.split(":")[1] != "AAtestTOKENtestTOKENtestTOKEN":
            return 401, {"ok": False, "error_code": 401, "description": "Unauthorized"}
        with self.lock:
            if method == "getMe":
                return 200, {"ok": True, "result": {"id": 1, "is_bot": True, "username": "TestLightsBot", "first_name": "Test Lights"}}
            if method == "getUpdates":
                end = time.time() + min(2, body.get("timeout", 0))
                while True:
                    got = [u for u in self.updates if u["update_id"] >= body.get("offset", 0)]
                    if got or time.time() >= end:
                        return 200, {"ok": True, "result": got}
                    self.lock.wait(end - time.time())
            if method == "sendMessage":
                self.next_mid += 1
                m = {"message_id": self.next_mid, "chat_id": body["chat_id"], "text": body["text"],
                     "reply_markup": body.get("reply_markup")}
                self.messages[self.next_mid] = m
                self.out.append(dict(m, method="send"))
                return 200, {"ok": True, "result": {"message_id": self.next_mid}}
            if method == "editMessageText":
                m = self.messages[body["message_id"]]
                m.update(text=body["text"], reply_markup=body.get("reply_markup"))
                self.out.append(dict(m, method="edit"))
                return 200, {"ok": True, "result": True}
            if method == "answerCallbackQuery":
                self.out.append({"method": "answer", "text": body.get("text"), "alert": body.get("show_alert")})
                return 200, {"ok": True, "result": True}
            if method == "setMyCommands":
                return 200, {"ok": True, "result": True}
        return 404, {"ok": False, "error_code": 404, "description": "Not Found"}


TG = FakeTelegram()
EL_LOG = []
CLAUDE_KEY = "sk-ant-api03-localtestkey0123456789"
CLAUDE_LOG = []


def fake_claude(headers, path, body):
    """The Messages API, checking the request the way the real one would."""
    if headers.get("x-api-key") != CLAUDE_KEY:
        return 401, {"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}}
    if headers.get("anthropic-version") != "2026-10-21":
        return 400, {"type": "error", "error": {"type": "invalid_request_error", "message": "bad anthropic-version"}}
    if path.startswith("/v1/models"):
        return 200, {"data": [{"id": "claude-opus-5-5", "type": "model"}], "has_more": False}
    problems = []
    if body.get("model") not in ("claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"):
        problems.append("model")
    if "thinking" in body or "temperature" in body:
        problems.append("thinking/temperature sent")
    oc = body.get("output_config") or {}
    if oc.get("effort") != "low" or (oc.get("format") or {}).get("type") != "json_schema":
        problems.append("output_config")
    schema = (oc.get("format") or {}).get("schema") or {}
    if schema.get("additionalProperties") is not False or schema.get("required") != ["text"]:
        problems.append("schema")
    if body.get("model") in ("claude-opus-5-5", "claude-sonnet-5-5"):
        if body.get("fallbacks") != "default" or headers.get("anthropic-beta") != "server-side-fallback-2026-07-01":
            problems.append("fallbacks")
    elif "fallbacks" in body:
        problems.append("fallbacks on a model without them")
    msgs = body.get("messages") or []
    if len(msgs) != 1 or msgs[0].get("role") != "user" or not body.get("system"):
        problems.append("messages/system")
    CLAUDE_LOG.append({"headers": {k: v for k, v in headers.items() if k.lower() != "x-api-key"}, "body": body,
                       "problems": problems})
    if problems:
        return 400, {"type": "error", "error": {"type": "invalid_request_error", "message": ", ".join(problems)}}
    instruction = msgs[0]["content"]
    if "REFUSE" in instruction:
        return 200, {"type": "message", "role": "assistant", "content": [], "stop_reason": "refusal",
                     "stop_details": {"type": "refusal", "category": None}}
    again = "different version" in instruction
    first = instruction.split("\n")[0]
    text = ("Ho ho ho! " if again else "") + "Hey everybody, a huge holiday welcome to " + \
        (first.split(" the ", 1)[1].split(" to ")[0].split(" and ")[0] if " the " in first else "our friends") + \
        "! Thanks so much for coming out to the light show tonight."
    return 200, {"type": "message", "role": "assistant", "model": body["model"],
                 "content": [{"type": "thinking", "thinking": "", "signature": "x"},
                             {"type": "text", "text": json.dumps({"text": text})}],
                 "stop_reason": "end_turn", "usage": {"input_tokens": 300, "output_tokens": 80}}


def fake_speech(text):
    """macOS say -> 24 kHz 16-bit mono, and letter timings spread over the speech."""
    with tempfile.TemporaryDirectory() as tmp:
        aiff, wav = os.path.join(tmp, "a.aiff"), os.path.join(tmp, "a.wav")
        subprocess.run(["say", "-o", aiff, text], check=True)
        subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@24000", "-c", "1", aiff, wav], check=True)
        with wave.open(wav) as w:
            raw = w.readframes(w.getnframes())
    import array
    a = array.array("h")
    a.frombytes(raw)
    per = 240
    loud = [max((abs(x) for x in a[i:i + per]), default=0) for i in range(0, len(a), per)]
    on = [i for i, v in enumerate(loud) if v > 1500]
    t0, t1 = (on[0] * per / 24000, (on[-1] + 1) * per / 24000) if on else (0, len(a) / 24000)
    weights = [0.4 if c == " " else 1.0 for c in text]
    total = sum(weights)
    starts, ends, t = [], [], t0
    for w_ in weights:
        d = (t1 - t0) * w_ / total
        starts.append(round(t, 3))
        ends.append(round(t + d, 3))
        t += d
    return raw, {"characters": list(text), "character_start_times_seconds": starts, "character_end_times_seconds": ends}


PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shout Outs (mock FPP)</title>
<style>:root{--bs-border-color:#495057;--bs-body-bg:#212529;--bs-secondary-bg:#343a40;--bs-secondary-color:#adb5bd;
--bs-success:#198754;--bs-info:#0dcaf0;--bs-warning:#ffc107;--bs-danger:#dc3545;--bs-white:#fff}
body{background:#1a1d20;color:#dee2e6;font-family:system-ui;padding:1rem}
.btn{border:1px solid #6c757d;background:#343a40;color:#dee2e6;border-radius:.3rem;padding:.3rem .7rem;cursor:pointer}
.btn-success{background:#198754;border-color:#198754;color:#fff}.btn:disabled{opacity:.4}
.form-control,.form-select{background:#2b3035;color:#dee2e6;border:1px solid #495057;border-radius:.3rem;padding:.3rem .5rem}
</style></head><body><h1 style="font-size:1.4rem">Status/Control &rsaquo; Shout Outs <small style="color:#888">(mock FPP)</small></h1>
%s</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def plugin(self, verb, body):
        r = subprocess.run([PY, os.path.join(PLUGIN, "shoutouts.py"), "api", verb], input=json.dumps(body or {}),
                           capture_output=True, text=True, env=ENV, timeout=180)
        try:
            return json.loads(r.stdout)
        except ValueError:
            return {"ok": False, "message": "no answer: " + r.stderr[-400:]}

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        try:
            return json.loads(raw or b"{}")
        except ValueError:
            return {}

    def do_GET(self):
        u = urlparse(self.path)
        p = u.path
        if p == "/":
            return self.send(200, PAGE % open(os.path.join(PLUGIN, "shoutouts.php")).read(), "text/html")
        if p == "/test/xlights_rgbeffects.xml":
            show = os.path.dirname(PLUGIN)
            return self.send(200, open(os.path.join(show, "xlights_rgbeffects.xml"), "rb").read(), "text/xml")
        if p == "/api/plugin/fpp-plugin-ShoutOuts/status":
            return self.send(200, self.plugin("status", {}))
        if p == "/api/plugin/fpp-plugin-ShoutOuts/audio":
            qs = parse_qs(u.query)
            if qs.get("voice"):
                a = self.plugin("samplePath", {"voice": qs["voice"][0]})
            else:
                a = self.plugin("audioPath", {"id": qs.get("id", [""])[0]})
            if not a.get("ok"):
                return self.send(404, a)
            return self.send(200, open(a["path"], "rb").read(), "audio/mpeg" if a["path"].endswith(".mp3") else "audio/wav")
        if p == "/api/models":
            return self.send(200, MODELS)
        if p == "/api/playlists":
            names = PLAYLISTS + (["Shout Outs"] if os.path.exists(os.path.join(MEDIA, "playlists", "Shout Outs.json")) else [])
            return self.send(200, names)
        if p == "/api/system/info":
            top = max(m["StartChannel"] - 1 + m["ChannelCount"] for m in MODELS)
            return self.send(200, {"channelRanges": "0-%d" % (max(top, 46268) - 1)})
        if p == "/api/fppd/status":
            return self.send(200, PLAYER.status())
        if p == "/mock/start":
            PLAYER.start_main()
            return self.send(200, {"ok": True})
        if p == "/mock/tg/say":
            q = parse_qs(u.query)
            TG.say(int(q["chat"][0]), q["text"][0])
            return self.send(200, {"ok": True})
        if p == "/mock/tg/tap":
            q = parse_qs(u.query)
            TG.tap(int(q["chat"][0]), int(q["mid"][0]), q["data"][0])
            return self.send(200, {"ok": True})
        if p.startswith("/claude/"):
            code, answer = fake_claude({k.lower(): v for k, v in self.headers.items()}, p[len("/claude"):] + ("?" + u.query if u.query else ""), {})
            return self.send(code, answer)
        if p == "/mock/el/log":
            return self.send(200, EL_LOG[-10:])
        if p == "/mock/claude/log":
            return self.send(200, CLAUDE_LOG[-10:])
        if p == "/mock/tg/out":
            return self.send(200, TG.out[-30:])
        if p == "/mock/log":
            return self.send(200, PLAYER.log[-40:])
        if p == "/el/v2/voices":
            return self.send(200, {"voices": [
                {"voice_id": "v_alpha", "name": "Alpha", "category": "premade", "labels": {"gender": "female", "accent": "american"}, "preview_url": None},
                {"voice_id": "v_bravo", "name": "Bravo", "category": "premade", "labels": {"gender": "male"}, "preview_url": None}],
                "has_more": False, "next_page_token": None})
        if p.startswith("/el/v1/voices/"):
            return self.send(200, {"voice_id": p.rsplit("/", 1)[1], "preview_url": None})
        if p == "/el/v1/models":
            return self.send(200, [{"model_id": "eleven_multilingual_v2", "name": "Eleven Multilingual v2", "can_do_text_to_speech": True},
                                   {"model_id": "eleven_flash_v2_5", "name": "Eleven Flash v2.5", "can_do_text_to_speech": True}])
        if p == "/el/v1/user/subscription":
            return self.send(200, {"character_count": 1234, "character_limit": 100000, "tier": "starter", "next_character_count_reset_unix": int(time.time()) + 86400 * 9})
        self.send(404, {"ok": False})

    def do_POST(self):
        p = urlparse(self.path).path
        b = self.body()
        if p == "/api/plugin/fpp-plugin-ShoutOuts/do":
            a = self.plugin(b.get("verb", ""), b)
            return self.send(200 if a.get("ok") else 400, a)
        if p.startswith("/claude/"):
            code, answer = fake_claude({k.lower(): v for k, v in self.headers.items()}, p[len("/claude"):], b)
            return self.send(code, answer)
        if p.startswith("/tg/bot"):
            token, _, method = p[len("/tg/bot"):].partition("/")
            code, answer = TG.call(token, method, b)
            return self.send(code, answer)
        if p == "/api/command":
            PLAYER.command(b.get("command"), b.get("args") or [])
            return self.send(200, {"Status": "OK"})
        if p.startswith("/el/v1/text-to-speech/") and p.endswith("/with-timestamps"):
            if self.headers.get("xi-api-key", "") != "test_key_local_0123456789":
                return self.send(401, {"detail": {"status": "invalid_api_key", "message": "Invalid API key"}})
            import base64
            EL_LOG.append(b)
            raw, align = fake_speech(b.get("text", ""))
            return self.send(200, {"audio_base64": base64.b64encode(raw).decode(), "alignment": align, "normalized_alignment": align})
        self.send(404, {"ok": False})


def ticker():
    while True:
        PLAYER.tick()
        time.sleep(0.1)


if __name__ == "__main__":
    print("media folder:", MEDIA, flush=True)
    threading.Thread(target=ticker, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    daemon = subprocess.Popen([PY, os.path.join(PLUGIN, "shoutouts.py"), "run"], env=ENV)
    print("open http://127.0.0.1:%d/" % PORT, flush=True)
    try:
        daemon.wait()
    except KeyboardInterrupt:
        daemon.terminate()
