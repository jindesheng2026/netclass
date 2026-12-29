# -*- coding: utf-8 -*-
"""阶梯并发探测：找出站点在几人同时组卷时开始出问题。

用法：
    python tools/_load_probe.py 2        # 2 人并发
    python tools/_load_probe.py 4 --zip  # 4 人并发，并且每人都下 zip
"""
import sys
import os
import re
import time
import json
import threading
import subprocess
import requests
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = 'http://127.0.0.1:8000'
N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2
WITH_ZIP = '--zip' in sys.argv
BATCH = 'PROBE' + datetime.now().strftime('%m%d%H%M%S')


def alive():
    try:
        return requests.get(BASE + '/redeem', timeout=8).status_code == 200
    except Exception:
        return False


def mem():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe', '/FO', 'CSV'],
                             capture_output=True, text=True, timeout=10).stdout
        t = 0
        for line in out.splitlines()[1:]:
            p = [x.strip('"') for x in line.split('","')]
            if len(p) >= 5:
                t += int(p[4].replace(',', '').replace(' K', '').strip() or 0)
        return t // 1024
    except Exception:
        return -1


def issue(n):
    s = requests.Session()
    s.post(BASE + '/login', data={'username': 'teacher', 'password': 'teacher123'},
           allow_redirects=False, timeout=20)
    s.post(BASE + '/teacher/codes', data={'n': n, 'grade': '七年级', 'quota': 1, 'batch': BATCH},
           timeout=60)
    import sqlite3
    con = sqlite3.connect(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                       'data', 'app.db'))
    rows = con.execute('SELECT code FROM redeem_codes WHERE batch=? ORDER BY id', (BATCH,)).fetchall()
    con.close()
    return [r[0] for r in rows]


def one(code):
    s = requests.Session()
    t = time.time()
    try:
        s.post(BASE + '/redeem', data={'code': code}, allow_redirects=False, timeout=30)
        r = s.post(BASE + '/make/go',
                   data={'grade': '七年级', 'term': '上册', 'subject': '数学', 'city': '深圳',
                         'edition': '北师大版', 'diff': '中', 'unit': '1', 'mid': '1', 'final': '1'},
                   allow_redirects=False, timeout=300)
        m = re.search(r'/make/batch/(\d+)', r.headers.get('Location', ''))
        if not m:
            return ('fail', time.time() - t, 'no batch')
        bid = int(m.group(1))
        s.get(BASE + '/make/batch/%d' % bid, timeout=120)
        if WITH_ZIP:
            z = s.get(BASE + '/make/batch/%d/zip' % bid, timeout=600)
            if z.status_code != 200 or z.content[:2] != b'PK':
                return ('fail', time.time() - t, 'zip %d' % z.status_code)
        return ('ok', time.time() - t, 'bid=%d' % bid)
    except Exception as e:
        return ('fail', time.time() - t, str(e)[:70])


def main():
    print('并发 %d，zip=%s，批次 %s' % (N, WITH_ZIP, BATCH))
    if not alive():
        print('服务当前不可用，先启动')
        return
    codes = issue(N)
    print('拿到码 %d 个' % len(codes))
    if len(codes) < N:
        print('码不够')
        return
    base = mem()
    stop = False
    peak = {'m': base}

    def watch():
        while not stop:
            m = mem()
            if m > peak['m']:
                peak['m'] = m
            time.sleep(0.3)

    th = threading.Thread(target=watch, daemon=True)
    th.start()
    out = []
    lock = threading.Lock()

    def w(c):
        r = one(c)
        with lock:
            out.append(r)

    t0 = time.time()
    ts = [threading.Thread(target=w, args=(c,)) for c in codes]
    [t.start() for t in ts]
    [t.join() for t in ts]
    wall = time.time() - t0
    stop = True
    time.sleep(0.4)
    ok = [x for x in out if x[0] == 'ok']
    print('完成 %d/%d，墙钟 %.1fs，单请求 最快 %.1fs / 最慢 %.1fs' % (
        len(ok), N, wall, min(x[1] for x in out), max(x[1] for x in out)))
    print('内存 基线 %d MB → 峰值 %d MB' % (base, peak['m']))
    for x in out:
        if x[0] != 'ok':
            print('  失败:', x[2])
    time.sleep(2)
    print('结束后服务存活:', alive())


if __name__ == '__main__':
    main()
