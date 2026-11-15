"""notify: ping the operator's phone when the pipeline needs them.

    python3 tools/notify.py "Task 014 needs you: stage 3.7 USER: paste the sandbox verifier file X"
    python3 tools/notify.py --test
    python3 tools/notify.py --dry-run ["message"]
    python3 tools/notify.py --self-test

Reads one provider and its keys from ~/.hg_notify.json (or the path in HG_NOTIFY_CONFIG), outside the repo, and
sends the given text, plain and cut to 300 characters, over HTTPS through CallMeBot WhatsApp, CallMeBot Signal,
Telegram or ntfy. It adds nothing to the text and never prints a key, token, topic, chat id or full phone number.
No config prints one line and exits 0, so a ping never breaks the pipeline; exit 1 only when the config is broken or
the send fails (the HTTP status is printed). Other tools import notify(text, config=None) -> bool, which never
raises. Setup per provider: docs/v3/NOTIFY.md.
"""
import argparse
import json
import os
import re
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request

MAX_CHARS = 300
TIMEOUT = 10
TEST_TEXT = "HarmonyGames pipeline: test ping"
DEFAULT_CONFIG = "~/.hg_notify.json"
NEEDS = {
    "callmebot_whatsapp": ("phone", "apikey"),
    "callmebot_signal": ("phone", "apikey"),
    "telegram": ("token", "chat_id"),
    "ntfy": ("topic",),
}
BASES = {
    "callmebot_whatsapp": "https://api.callmebot.com",
    "callmebot_signal": "https://signal.callmebot.com",
    "telegram": "https://api.telegram.org",
    "ntfy": "https://ntfy.sh",
}
SECRET_KEYS = ("apikey", "token", "topic", "chat_id", "phone")
_BASE_OVERRIDE = None  # --self-test only: replaces every provider's scheme and host so nothing leaves 127.0.0.1


class ConfigError(Exception):
    pass


def _say(line):
    print(line, file=sys.stderr)


def _val(cfg, key):
    v = cfg.get(key)
    return "" if v is None else str(v).strip()


def config_path():
    return os.path.expanduser(os.environ.get("HG_NOTIFY_CONFIG") or DEFAULT_CONFIG)


def shown(path):
    home = os.path.expanduser("~")
    return "~" + path[len(home):] if home not in ("", os.sep) and path.startswith(home + os.sep) else path


def load_config(path=None):
    """The config dict, or None when the file does not exist; ConfigError when it cannot be used."""
    path = path or config_path()
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except json.JSONDecodeError as e:
        raise ConfigError(f"{shown(path)} is not valid JSON (line {e.lineno}, column {e.colno})")
    except (OSError, UnicodeDecodeError) as e:
        raise ConfigError(f"cannot read {shown(path)} ({type(e).__name__})")
    if not isinstance(cfg, dict):
        raise ConfigError(f"{shown(path)} must hold one JSON object")
    try:
        if os.stat(path).st_mode & (stat.S_IRWXG | stat.S_IRWXO):
            _say(f"notify: warning: {shown(path)} is open to other users; run chmod 600 on it")
    except OSError:
        pass
    return cfg


def clean(text):
    """Plain text, at most MAX_CHARS characters."""
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", str(text)).strip()
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS - 3].rstrip() + "..."
    return text


def build_request(text, cfg):
    """(method, url, body bytes or None, headers) for the config's provider; text is already clean."""
    provider = cfg.get("provider")
    if provider not in NEEDS:
        raise ConfigError(f"unknown provider {provider!r}; use one of {', '.join(NEEDS)}")
    missing = [k for k in NEEDS[provider] if not _val(cfg, k)]
    if missing:
        raise ConfigError(f"{provider} needs {' and '.join(missing)} in the config")
    v = {k: _val(cfg, k) for k in NEEDS[provider]}
    base = _BASE_OVERRIDE or BASES[provider]
    if provider == "ntfy" and not _BASE_OVERRIDE and _val(cfg, "server"):
        base = _val(cfg, "server").rstrip("/")
        if not base.startswith("https://"):
            raise ConfigError("ntfy server must start with https://")
    headers = {"User-Agent": "hg-notify/1"}
    if provider == "callmebot_whatsapp":
        q = urllib.parse.urlencode([("phone", v["phone"]), ("text", text), ("apikey", v["apikey"])])
        return "GET", f"{base}/whatsapp.php?{q}", None, headers
    if provider == "callmebot_signal":
        q = urllib.parse.urlencode([("phone", v["phone"]), ("apikey", v["apikey"]), ("text", text)])
        return "GET", f"{base}/signal/send.php?{q}", None, headers
    if provider == "telegram":
        headers["Content-Type"] = "application/json"
        body = json.dumps({"chat_id": v["chat_id"], "text": text}, ensure_ascii=False).encode("utf-8")
        return "POST", f"{base}/bot{v['token']}/sendMessage", body, headers
    headers["Content-Type"] = "text/plain; charset=utf-8"
    return "POST", f"{base}/{urllib.parse.quote(v['topic'], safe='')}", text.encode("utf-8"), headers


def redact(s, cfg):
    """s with every secret in cfg masked, raw or URL-encoded; a phone keeps its last four digits."""
    if not isinstance(cfg, dict):
        return s
    pairs = []
    for k in SECRET_KEYS:
        v = _val(cfg, k)
        if v:
            mask = "***" + v[-4:] if k == "phone" and len(v) >= 8 else "***"
            pairs += [(form, mask) for form in {v, urllib.parse.quote(v, safe=""), urllib.parse.quote_plus(v)}]
    for form, mask in sorted(pairs, key=lambda p: -len(p[0])):
        s = s.replace(form, mask)
    return s


def _send(text, config=None, dry_run=False):
    """'sent', 'skipped' or 'failed', each with one line on stderr (a dry run prints to stdout); never raises."""
    cfg, provider = config, "notify"
    try:
        if cfg is None:
            path = config_path()
            cfg = load_config(path)
            if cfg is None:
                _say(f"notify: no {shown(path)}, ping skipped")
                return "skipped"
        if not isinstance(cfg, dict):
            raise ConfigError("the config must be a JSON object")
        text = clean(text)
        if not text:
            _say("notify: empty message, ping skipped")
            return "skipped"
        method, url, body, headers = build_request(text, cfg)
        provider = cfg["provider"]
        if dry_run:
            print(f"notify: dry run, nothing sent\nprovider: {provider}\n{method} {redact(url, cfg)}")
            if body is not None:
                print("body: " + redact(body.decode("utf-8"), cfg))
            return "skipped"
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            status = resp.status
        if 200 <= status < 300:
            _say(f"notify: sent via {provider}")
            return "sent"
        _say(f"notify: {provider} send failed: HTTP {status}")
    except ConfigError as e:
        _say(f"notify: config error: {redact(str(e), cfg)}")
    except urllib.error.HTTPError as e:
        _say(f"notify: {provider} send failed: HTTP {e.code} {redact(str(e.reason), cfg)}")
        e.close()
    except urllib.error.URLError as e:
        _say(f"notify: {provider} send failed: no connection ({redact(str(e.reason), cfg)})")
    except Exception as e:
        _say(f"notify: {provider} send failed: {type(e).__name__}: {redact(str(e), cfg)}")
    return "failed"


def notify(text, config=None):
    """Send text to the operator's phone. True only when the provider accepted it; never raises."""
    return _send(text, config) == "sent"


def self_test():
    import contextlib
    import io
    import socket
    import subprocess
    import tempfile
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    global _BASE_OVERRIDE
    seen, passed = [], []

    class Handler(BaseHTTPRequestHandler):
        def _answer(self):
            n = int(self.headers.get("Content-Length") or 0)
            u = urllib.parse.urlsplit(self.path)
            seen.append({"method": self.command, "path": u.path, "raw": u.query,
                         "query": urllib.parse.parse_qs(u.query), "body": self.rfile.read(n),
                         "type": self.headers.get("Content-Type", "")})
            self.send_response(403 if "badkey" in self.path or u.path.startswith("/fail") else 200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"ok")

        do_GET = do_POST = _answer

        def log_message(self, *args):
            pass

    def run(cfg, text, dry=False):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            got = _send(text, cfg, dry_run=dry)
        return got, out.getvalue()

    def ok(name, cond, detail=""):
        if not cond:
            raise SystemExit(f"self-test FAILED: {name}\n  {detail}")
        passed.append(name)
        print(f"ok  {name}")

    def cli(args, env):
        p = subprocess.run([sys.executable, os.path.abspath(__file__)] + args, env=env,
                           capture_output=True, text=True, timeout=60)
        return p.returncode, (p.stdout + p.stderr).strip()

    msg = "Task 014 needs you: stage 3.7 USER: paste file X & reply ü? +1"
    wa = {"provider": "callmebot_whatsapp", "phone": "+911234567890", "apikey": "SECRETKEY1"}
    sg = {"provider": "callmebot_signal", "phone": "+911234567890", "apikey": "SECRETKEY2"}
    tg = {"provider": "telegram", "token": "123456:SECRETTOKEN", "chat_id": "98765"}
    nt = {"provider": "ntfy", "topic": "hg-SECRETTOPIC"}
    secrets = ["SECRETKEY", "SECRETTOKEN", "SECRETTOPIC", "98765", "911234567890"]

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    local = "http://127.0.0.1:%d" % srv.server_address[1]
    _BASE_OVERRIDE = local
    try:
        got, _ = run(wa, msg)
        r = seen[-1]
        ok("callmebot_whatsapp: GET /whatsapp.php with phone, text, apikey in that order",
           got == "sent" and r["method"] == "GET" and r["path"] == "/whatsapp.php"
           and [p.split("=")[0] for p in r["raw"].split("&")] == ["phone", "text", "apikey"]
           and r["query"] == {"phone": [wa["phone"]], "text": [msg], "apikey": [wa["apikey"]]}, r)
        got, _ = run(sg, msg)
        r = seen[-1]
        ok("callmebot_signal: GET /signal/send.php with phone, apikey, text in that order",
           got == "sent" and r["method"] == "GET" and r["path"] == "/signal/send.php"
           and [p.split("=")[0] for p in r["raw"].split("&")] == ["phone", "apikey", "text"]
           and r["query"] == {"phone": [sg["phone"]], "apikey": [sg["apikey"]], "text": [msg]}, r)
        got, _ = run(tg, msg)
        r = seen[-1]
        ok("telegram: POST /bot<token>/sendMessage with JSON chat_id and text",
           got == "sent" and r["method"] == "POST" and r["path"] == "/bot123456:SECRETTOKEN/sendMessage"
           and r["type"].startswith("application/json")
           and json.loads(r["body"].decode("utf-8")) == {"chat_id": "98765", "text": msg}, r)
        got, _ = run(nt, msg)
        r = seen[-1]
        ok("ntfy: POST /<topic> with the text as a UTF-8 body",
           got == "sent" and r["method"] == "POST" and r["path"] == "/hg-SECRETTOPIC"
           and r["type"].startswith("text/plain") and r["body"] == msg.encode("utf-8"), r)
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            ok("notify() returns True on a 2xx answer", notify(msg, nt) is True)

        _BASE_OVERRIDE = None
        urls = {c["provider"]: build_request("hi", c)[1] for c in (wa, sg, tg, nt)}
        own = build_request("hi", dict(nt, server="https://ntfy.example.org/"))[1]
        try:
            build_request("hi", dict(nt, server="http://ntfy.example.org"))
            plain_http = True
        except ConfigError:
            plain_http = False
        _BASE_OVERRIDE = local
        ok("production URLs are https on api.callmebot.com, signal.callmebot.com, api.telegram.org, ntfy.sh",
           urls["callmebot_whatsapp"].startswith("https://api.callmebot.com/whatsapp.php?phone=")
           and urls["callmebot_signal"].startswith("https://signal.callmebot.com/signal/send.php?phone=")
           and urls["telegram"] == "https://api.telegram.org/bot123456:SECRETTOKEN/sendMessage"
           and urls["ntfy"] == "https://ntfy.sh/hg-SECRETTOPIC", urls)
        ok("ntfy: the config's server is used, an http:// server is refused",
           own == "https://ntfy.example.org/hg-SECRETTOPIC" and not plain_http, own)

        got, _ = run(wa, "x" * 1000)
        sent = seen[-1]["query"]["text"][0]
        ok("truncation: 1000 characters arrive as 300 ending in '...'",
           got == "sent" and len(sent) == 300 and sent.endswith("..."), len(sent))
        ok("clean(): 300 kept whole, 301 cut to 300, control characters dropped",
           clean("a" * 300) == "a" * 300 and len(clean("a" * 301)) == 300 and clean(" a\x07b\r\n") == "ab")

        got, out = run(dict(wa, apikey="badkey-SECRETKEY3"), msg)
        ok("send failure (whatsapp 403): 'failed', prints the HTTP status, never the key",
           got == "failed" and "HTTP 403" in out and "SECRETKEY3" not in out and "badkey" not in out, out)
        got, out = run(dict(nt, topic="fail-SECRETTOPIC"), msg)
        ok("send failure (ntfy 403): 'failed', prints the HTTP status, never the topic",
           got == "failed" and "HTTP 403" in out and "SECRETTOPIC" not in out, out)
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        dead = s.getsockname()[1]
        s.close()
        _BASE_OVERRIDE = "http://127.0.0.1:%d" % dead
        got, out = run(tg, msg)
        _BASE_OVERRIDE = local
        ok("no server listening: 'failed' without raising or printing the token",
           got == "failed" and "SECRETTOKEN" not in out and "98765" not in out, out)

        n = len(seen)
        for c in (wa, sg, tg, nt):
            got, out = run(c, msg, dry=True)
            ok(f"--dry-run {c['provider']}: provider and redacted URL, nothing sent",
               got == "skipped" and f"provider: {c['provider']}" in out and "***" in out
               and not any(x in out for x in secrets) and len(seen) == n, out)

        got, out = run({"provider": "pigeon"}, msg)
        ok("unknown provider: 'failed' with a clear message", got == "failed" and "unknown provider" in out, out)
        got, out = run({"provider": "telegram", "token": "123456:SECRETTOKEN"}, msg)
        ok("missing key: names chat_id, hides the token",
           got == "failed" and "chat_id" in out and "SECRETTOKEN" not in out, out)

        with tempfile.TemporaryDirectory() as tmp:
            env = {k: v for k, v in os.environ.items() if k != "HG_NOTIFY_CONFIG"}
            env["HOME"] = tmp
            for args in (["hello"], ["--test"], ["--dry-run"]):
                code, out = cli(args, env)
                ok(f"no config, CLI {' '.join(args)}: exit 0 and one clear line",
                   code == 0 and out == "notify: no ~/.hg_notify.json, ping skipped", (code, out))
            other = os.path.join(tmp, "elsewhere.json")
            code, out = cli(["hello"], dict(env, HG_NOTIFY_CONFIG=other))
            ok("HG_NOTIFY_CONFIG moves the config path",
               code == 0 and out == "notify: no ~/elsewhere.json, ping skipped", (code, out))
            bad = os.path.join(tmp, "bad.json")
            with open(bad, "w") as f:
                f.write("{not json")
            code, out = cli(["hello"], dict(env, HG_NOTIFY_CONFIG=bad))
            ok("broken config file: exit 1, clear message, no traceback",
               code == 1 and "not valid JSON" in out and "Traceback" not in out, (code, out))

            saved = os.environ.get("HG_NOTIFY_CONFIG")
            os.environ["HG_NOTIFY_CONFIG"] = other
            out = io.StringIO()
            try:
                with contextlib.redirect_stderr(out):
                    r = notify("hello")
            finally:
                if saved is None:
                    os.environ.pop("HG_NOTIFY_CONFIG", None)
                else:
                    os.environ["HG_NOTIFY_CONFIG"] = saved
            ok("notify() with no config: False, one line, no exception",
               r is False and "ping skipped" in out.getvalue())

            perm = os.path.join(tmp, "perm.json")
            with open(perm, "w") as f:
                json.dump(nt, f)
            warned = []
            for mode in (0o644, 0o600):
                os.chmod(perm, mode)
                out = io.StringIO()
                with contextlib.redirect_stderr(out):
                    load_config(perm)
                warned.append("chmod 600" in out.getvalue())
            ok("config open to other users warns to chmod 600; a private one is silent",
               warned == [True, False], warned)
    finally:
        _BASE_OVERRIDE = None
        srv.shutdown()
        srv.server_close()
    print(f"self-test OK ({len(passed)} checks)")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="notify.py", description=__doc__.splitlines()[0])
    ap.add_argument("message", nargs="?", help=f"the text to send, plain, cut to {MAX_CHARS} characters")
    ap.add_argument("--test", action="store_true", help=f"send '{TEST_TEXT}'")
    ap.add_argument("--dry-run", action="store_true", help="print the provider and the redacted URL; send nothing")
    ap.add_argument("--self-test", action="store_true", help="offline tests against a local HTTP server")
    a = ap.parse_args(argv)
    if a.self_test:
        self_test()
        return 0
    if a.test and a.message is not None:
        ap.error("give a message or --test, not both")
    text = TEST_TEXT if a.test or (a.dry_run and a.message is None) else a.message
    if text is None:
        ap.error("give a message, --test, --dry-run or --self-test")
    return 1 if _send(text, dry_run=a.dry_run) == "failed" else 0


if __name__ == "__main__":
    sys.exit(main())
