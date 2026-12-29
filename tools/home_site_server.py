# -*- coding: utf-8 -*-
"""深圳各小区最低单价房源 —— 静态站点服务 + 关注名单读写接口
根目录：E:\\jin\\netclass\\home
监听：0.0.0.0:8021（内网 192.168.3.12:8021 可访问；外网靠 cloudflared 隧道，隧道路径不开放 POST）

接口（仅本机/内网）：
  GET  /api/watchlist           返回当前关注名单
  POST /api/watchlist/add        {"code": "xq-..."}  加入名单并重建关注页
  POST /api/watchlist/remove    {"code": "xq-..."}  从名单删除并重建关注页
"""
import json
import os
import shutil
import subprocess
import sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = r"E:\jin\netclass\home"
PROJECT_ROOT = r"C:\Users\Lenovo\Doubao\chats\2026-12-10\new-chat"
PY = r"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8021
HOST = "0.0.0.0"

WATCHLIST_SRC = os.path.join(PROJECT_ROOT, "data", "watchlist.json")
HISTORY_SRC = os.path.join(PROJECT_ROOT, "data", "watch_history.json")
WATCH_FULL_SRC = os.path.join(PROJECT_ROOT, "data", "watch_listings.json")
SITE_DIR = os.path.join(PROJECT_ROOT, "深圳小区最低价房源")


def _read_watchlist():
    try:
        with open(WATCHLIST_SRC, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"updated": "", "items": []}


def _run_script(script, args, timeout):
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [PY, "-X", "utf8", os.path.join("scripts", script)] + args,
        cwd=PROJECT_ROOT, env=env, capture_output=True, text=True, timeout=timeout,
    )


def _rebuild_and_sync(fetch=None, code=None):
    """名单改动后：按需刷新中原全量列表 → 重建 watch.html / watch.json / 索引 → 同步到站点根目录。"""
    if fetch == "add" and code:
        rf = _run_script("fetch_watch_listings.py", [code], 180)
        if rf.returncode != 0:
            raise RuntimeError("全量列表抓取失败: " + (rf.stderr or rf.stdout)[-300:])
    elif fetch == "rm" and code:
        _run_script("fetch_watch_listings.py", ["rm", code], 30)

    r = _run_script("build_watch.py", [], 120)
    if r.returncode != 0:
        raise RuntimeError("build_watch.py 失败: " + (r.stderr or r.stdout)[-500:])

    # 站点根目录需要的文件
    pairs = [
        (os.path.join(SITE_DIR, "watch.html"), os.path.join(ROOT, "watch.html")),
        (os.path.join(SITE_DIR, "data", "watch.json"), os.path.join(ROOT, "data", "watch.json")),
        (os.path.join(SITE_DIR, "data", "community_index.json"),
         os.path.join(ROOT, "data", "community_index.json")),
        (WATCHLIST_SRC, os.path.join(ROOT, "data", "watchlist.json")),
        (HISTORY_SRC, os.path.join(ROOT, "data", "watch_history.json")),
        (WATCH_FULL_SRC, os.path.join(ROOT, "data", "watch_listings.json")),
    ]
    for src, dst in pairs:
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "ok"


def _run_code(sub, code):
    """跑 build_watch.py 的 code 子命令，退出码：1=改动 / 0=未变 / -1=找不到。"""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    r = subprocess.run(
        [PY, "-X", "utf8", os.path.join("scripts", "build_watch.py"), sub, code],
        cwd=PROJECT_ROOT, env=env, capture_output=True, text=True, timeout=60,
    )
    try:
        return int((r.stdout or "").strip() or r.returncode)
    except ValueError:
        return r.returncode


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    # ---------- 工具 ----------
    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        try:
            n = int(self.headers.get("Content-Length", 0) or 0)
            if n <= 0 or n > 65536:
                return {}
            return json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception:
            return None

    # ---------- 路由 ----------
    def do_GET(self):
        if self.path.split("?")[0].startswith("/api/watchlist"):
            self._send_json(_read_watchlist())
            return
        super().do_GET()

    def do_POST(self):
        path = self.path.split("?")[0]
        if path == "/api/watchlist/add":
            body = self._read_body()
            if not body or not body.get("code"):
                return self._send_json({"ok": False, "error": "缺少 code"}, 400)
            code = str(body["code"])[:64]
            status = _run_code("addcode", code)
            if status == -1:
                return self._send_json({"ok": False, "error": "小区 code 不存在"}, 404)
            msg = _rebuild_and_sync(fetch="add", code=code)
            return self._send_json({"ok": True, "action": "added" if status == 1 else "already",
                                    "code": code, "msg": msg})
        if path == "/api/watchlist/remove":
            body = self._read_body()
            if not body or not body.get("code"):
                return self._send_json({"ok": False, "error": "缺少 code"}, 400)
            code = str(body["code"])[:64]
            status = _run_code("rmcode", code)
            msg = _rebuild_and_sync(fetch="rm", code=code)
            return self._send_json({"ok": True, "action": "removed" if status == 1 else "absent",
                                    "code": code, "msg": msg})
        self._send_json({"ok": False, "error": "not found"}, 404)

    # ---------- 静态资源 ----------
    def end_headers(self):
        p = self.path.split("?")[0].lower()
        if p.endswith((".jpg", ".jpeg", ".png", ".webp")):
            self.send_header("Cache-Control", "public, max-age=604800")
        else:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        # 只记错误，避免日志膨胀
        if str(args[1] if len(args) > 1 else "").startswith(("4", "5")):
            sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    os.chdir(ROOT)
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print("serving %s on http://%s:%d/" % (ROOT, HOST, PORT), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
