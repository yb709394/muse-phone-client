#!/usr/bin/env python3
"""Cloud/Sandbox client for Muse Shell v0.5.0.

Usage:
  phone.py status
  phone.py call <tool> ['<args-json>'] [--timeout N] [--save-img OUT.jpg]
  phone.py see [--vscreen] [--out /tmp/phone_screen.jpg]
  phone.py push <local_file> <remote_sdcard_path> [--no-scan]
  phone.py pull <remote_sdcard_path> <local_file>
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.environ.get("PHONE_TOKENS", os.path.join(HERE, "tokens.json"))
with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    _CFG = json.load(f)
ADMIN = _CFG["admin"]
BASE = (os.environ.get("PHONE_BASE") or _CFG.get("base_url") or "http://127.0.0.1:8390").rstrip("/")
UA = "muse-phone.py/2.1"


def req(method, path, body=None, timeout=65, retries=2):
    """HTTP request with safe retry for idempotent /call and read-only /wait /status."""
    last = None
    for attempt in range(retries + 1):
        r = urllib.request.Request(BASE + path, method=method)
        r.add_header("X-Token", ADMIN)
        r.add_header("User-Agent", UA)
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            r.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(r, data=data, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", errors="replace")
            if e.code in (502, 503, 504) and attempt < retries:
                time.sleep(1.5)
                continue
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, {"error": raw or f"http_{e.code}"}
        except Exception as e:
            last = e
            if attempt < retries:
                time.sleep(1.5)
    raise last


def call_tool(tool, args=None, timeout=60):
    deadline = time.time() + timeout
    cid = uuid.uuid4().hex[:12]
    try:
        code, res = req("POST", "/call",
                        {"id": cid, "tool": tool, "args": args or {}, "wait": 10},
                        timeout=25, retries=3)
        while code == 202 and res.get("pending") and time.time() < deadline:
            code, res = req("POST", "/wait", {"id": res["id"], "wait": 10}, timeout=25, retries=3)
        if code == 202:
            res = {"ok": False, "error": "phone_timeout_or_offline"}
        elif code >= 400 and "ok" not in res:
            res = {"ok": False, "error": res.get("error", f"http_{code}")}
    except Exception as e:
        res = {"ok": False, "error": f"transport: {e}"}
    return res


def cmd_see(argv):
    use_vs = "--vscreen" in argv
    out = "/tmp/phone_vscreen.jpg" if use_vs else "/tmp/phone_screen.jpg"
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    res = call_tool("vscreen.see" if use_vs else "a11y.see", {}, timeout=45)
    if not res.get("ok"):
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 1
    r = res.get("result") or {}
    b64 = r.pop("jpeg_base64", None)
    if not b64:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 1
    raw = base64.b64decode(b64)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(raw)
    r["saved_to"] = out
    r["bytes"] = len(raw)
    print(json.dumps({"ok": True, "result": r}, ensure_ascii=False, indent=1))
    return 0


def cmd_push(argv):
    if len(argv) < 2:
        print("usage: phone.py push <local_file> <remote_sdcard_path> [--no-scan]")
        return 2
    local_path, remote_path = argv[0], argv[1]
    scan = "--no-scan" not in argv
    chunk_size = 256 * 1024  # ~340KB base64 per chunk, fast & proxy-safe
    with open(local_path, "rb") as f:
        data = f.read()
    total = len(data)
    offset = 0
    chunks = 0
    while offset < total or total == 0:
        piece = data[offset:offset + chunk_size]
        is_last = (offset + len(piece)) >= total
        res = call_tool("files.write_b64", {
            "path": remote_path,
            "base64": base64.b64encode(piece).decode("ascii"),
            "append": offset > 0,
            "scan": scan and is_last,
        }, timeout=90)
        if not res.get("ok"):
            print(json.dumps(res, ensure_ascii=False, indent=1))
            return 1
        chunks += 1
        offset += len(piece)
        if total == 0:
            break
    print(json.dumps({
        "ok": True,
        "local": local_path,
        "remote": remote_path,
        "bytes": total,
        "chunks": chunks,
        "scanned": scan,
    }, ensure_ascii=False, indent=1))
    return 0


def cmd_pull(argv):
    if len(argv) < 2:
        print("usage: phone.py pull <remote_sdcard_path> <local_file>")
        return 2
    remote_path, local_path = argv[0], argv[1]
    os.makedirs(os.path.dirname(os.path.abspath(local_path)), exist_ok=True)
    offset = 0
    chunks = 0
    with open(local_path, "wb") as f:
        while True:
            res = call_tool("files.read_b64", {
                "path": remote_path,
                "offset": offset,
                "maxBytes": 256 * 1024,
            }, timeout=90)
            if not res.get("ok"):
                print(json.dumps(res, ensure_ascii=False, indent=1))
                return 1
            r = res["result"]
            raw = base64.b64decode(r["base64"])
            f.write(raw)
            offset += len(raw)
            chunks += 1
            if r.get("eof") or len(raw) == 0:
                break
    print(json.dumps({
        "ok": True,
        "remote": remote_path,
        "local": local_path,
        "bytes": offset,
        "chunks": chunks,
    }, ensure_ascii=False, indent=1))
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    sub = sys.argv[1]
    if sub == "status":
        code, res = req("GET", "/status")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if code == 200 else 1
    if sub == "see":
        return cmd_see(sys.argv[2:])
    if sub == "push":
        return cmd_push(sys.argv[2:])
    if sub == "pull":
        return cmd_pull(sys.argv[2:])
    if sub == "call":
        tool = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else {}
        timeout = 60.0
        if "--timeout" in sys.argv:
            timeout = float(sys.argv[sys.argv.index("--timeout") + 1])
        save_img = None
        if "--save-img" in sys.argv:
            save_img = sys.argv[sys.argv.index("--save-img") + 1]
        res = call_tool(tool, args, timeout=timeout)
        if save_img and res.get("ok") and isinstance(res.get("result"), dict) and "jpeg_base64" in res["result"]:
            raw = base64.b64decode(res["result"].pop("jpeg_base64"))
            os.makedirs(os.path.dirname(os.path.abspath(save_img)), exist_ok=True)
            with open(save_img, "wb") as f:
                f.write(raw)
            res["result"]["saved_to"] = save_img
            res["result"]["bytes"] = len(raw)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if res.get("ok") else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
