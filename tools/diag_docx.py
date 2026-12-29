# -*- coding: utf-8 -*-
"""诊断 docx 下载卡在哪个阶段：头部 / 首块 / 传输中途。"""
import os
import re
import sys
import time
import random
import sqlite3
from datetime import datetime

import requests

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://aijinlaoshi.com').rstrip('/')
BATCH = 'TESTDIAG' + datetime.now().strftime('%m%d%H%M%S')


def make_code():
    con = sqlite3.connect(DB)
    while True:
        d = ''.join(random.choice('0123456789') for _ in range(12))
        if not con.execute('SELECT 1 FROM redeem_codes WHERE code_key=?', (d,)).fetchone():
            break
    code = '%s %s %s' % (d[:4], d[4:8], d[8:])
    con.execute("""INSERT INTO redeem_codes(code,code_key,grade,quota,status,batch,created_at)
                   VALUES(?,?,?,?,'unused',?,?)""",
                (code, d, '七年级', 1, BATCH, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    con.commit()
    con.close()
    return code


def cleanup():
    con = sqlite3.connect(DB)
    ids = [r[0] for r in con.execute('SELECT id FROM make_batches WHERE code IN (SELECT code FROM redeem_codes WHERE batch=?)', (BATCH,))]
    for bid in ids:
        con.execute('DELETE FROM make_papers WHERE batch_id=?', (bid,))
        con.execute('DELETE FROM make_batches WHERE id=?', (bid,))
    con.execute('DELETE FROM redeem_codes WHERE batch=?', (BATCH,))
    con.commit()
    con.close()


s = requests.Session()
code = make_code()
print('目标 %s  测试码 %s' % (BASE, code))

t0 = time.time()
r = s.post(BASE + '/redeem', data={'code': code}, allow_redirects=False, timeout=120)
print('输码 %d  %.1fs' % (r.status_code, time.time() - t0))

t0 = time.time()
r = s.post(BASE + '/make/go',
           data={'grade': '七年级', 'term': '上册', 'subject': '数学', 'city': '深圳',
                 'edition': '北师大版', 'diff': '中', 'unit': '1', 'mid': '1', 'final': '1'},
           allow_redirects=False, timeout=300)
m = re.search(r'/make/batch/(\d+)', r.headers.get('Location', ''))
bid = int(m.group(1)) if m else None
print('组卷 %d  %.1fs  batch=%s' % (r.status_code, time.time() - t0, bid))
if not bid:
    cleanup()
    sys.exit(1)

t0 = time.time()
r = s.get(BASE + '/make/batch/%d' % bid, timeout=120)
pids = sorted({int(x) for x in re.findall(r'/make/paper/(\d+)', r.text)})
print('结果页 %d  %.1fs  %d 份' % (r.status_code, time.time() - t0, len(pids)))
pid = pids[0]

print('--- 开始下载 docx（pid=%d）---' % pid)
t0 = time.time()
try:
    r = s.get(BASE + '/make/paper/%d/docx' % pid, stream=True, timeout=(30, 45))
    print('  响应头 %.2fs  HTTP %d' % (time.time() - t0, r.status_code))
    for k in ('Content-Length', 'Content-Type', 'Content-Disposition', 'Transfer-Encoding', 'Content-Encoding'):
        v = r.headers.get(k)
        if v:
            print('    %s: %s' % (k, v[:90]))
    total = 0
    t1 = time.time()
    last = t1
    for chunk in r.iter_content(8192):
        total += len(chunk)
        now = time.time()
        if now - last > 5:
            print('    ...%.1fs 已收 %.0f KB' % (now - t1, total / 1024))
            last = now
        if now - t1 > 60:
            print('    超 60s 仍在收，已 %.0f KB，中断' % (total / 1024))
            break
    print('  完成 %.1fs  共 %.0f KB  头部=%s' % (time.time() - t1, total / 1024, r.content[:2] if total == 0 else 'ok'))
except Exception as e:
    print('  异常 %.1fs  %s' % (time.time() - t0, str(e)[:120]))

cleanup()
print('已清理 %s' % BATCH)
