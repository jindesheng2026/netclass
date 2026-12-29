# -*- coding: utf-8 -*-
"""公网端到端验证：从正式域名走一遍买家全流程。

用法：
    python tools/e2e_public.py                 # 默认 https://aijinlaoshi.com
    python tools/e2e_public.py http://127.0.0.1:8000
"""
import io
import os
import re
import sys
import time
import random
import sqlite3
import zipfile
from datetime import datetime

import requests

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://aijinlaoshi.com').rstrip('/')
BATCH = 'TESTPUB' + datetime.now().strftime('%m%d%H%M%S')
TMO = 90

rows = []


def say(ok, name, note=''):
    rows.append((name, ok, note))
    flag = 'OK  ' if ok else 'FAIL'
    print('  [%s] %s  %s' % (flag, name, note), flush=True)


def call(s, method, path, retry=2, **kw):
    """带重试的单次请求，返回 (resp, 耗时, 尝试次数)。"""
    kw.setdefault('timeout', TMO)
    last = None
    for i in range(retry + 1):
        t0 = time.time()
        try:
            r = getattr(s, method)(BASE + path, **kw)
            return r, time.time() - t0, i + 1
        except Exception as e:
            last = e
            if i < retry:
                time.sleep(2)
    raise last


def make_codes(n=1, grade='七年级', quota=1):
    con = sqlite3.connect(DB)
    out = []
    for _ in range(n):
        while True:
            d = ''.join(random.choice('0123456789') for _ in range(12))
            if not con.execute('SELECT 1 FROM redeem_codes WHERE code_key=?', (d,)).fetchone():
                break
        code = '%s %s %s' % (d[:4], d[4:8], d[8:])
        con.execute("""INSERT INTO redeem_codes(code,code_key,grade,quota,status,batch,created_at)
                       VALUES(?,?,?,?,'unused',?,?)""",
                    (code, d, grade, quota, BATCH, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        out.append(code)
    con.commit()
    con.close()
    return out


def cleanup():
    con = sqlite3.connect(DB)
    ids = [r[0] for r in con.execute('SELECT id FROM make_batches WHERE code IN (SELECT code FROM redeem_codes WHERE batch=?)', (BATCH,))]
    for bid in ids:
        con.execute('DELETE FROM make_papers WHERE batch_id=?', (bid,))
        con.execute('DELETE FROM make_batches WHERE id=?', (bid,))
    con.execute('DELETE FROM redeem_codes WHERE batch=?', (BATCH,))
    con.commit()
    con.close()
    return len(ids)


def main():
    print('=' * 66)
    print('公网端到端验证  %s  ->  %s' % (datetime.now().strftime('%Y-%m-%d %H:%M'), BASE))
    print('=' * 66)

    s = requests.Session()
    s.headers.update({'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) '
                                    'AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.47'})

    # 1 打开输码页
    r, dt, n = call(s, 'get', '/redeem')
    ok = r.status_code == 200 and '输入验证码' in r.text
    say(ok, '打开输码页', 'HTTP %d  %.1fs  重试%d次  %.1fKB' % (r.status_code, dt, n - 1, len(r.content) / 1024))
    if not ok:
        return

    # 2 造码
    code = make_codes(1)[0]
    say(True, '生成测试卡密', code)

    # 3 输码
    r, dt, n = call(s, 'post', '/redeem', data={'code': code}, allow_redirects=False)
    ok = r.status_code == 302 and '/make' in r.headers.get('Location', '')
    say(ok, '输入卡密跳组卷页', 'HTTP %d  %.1fs  重试%d次' % (r.status_code, dt, n - 1))
    if not ok:
        return

    # 4 组卷
    r, dt, n = call(s, 'post', '/make/go',
                    data={'grade': '七年级', 'term': '上册', 'subject': '数学', 'city': '深圳',
                          'edition': '北师大版', 'diff': '中', 'unit': '1', 'mid': '1', 'final': '1'},
                    allow_redirects=False, retry=1)
    loc = r.headers.get('Location', '')
    m = re.search(r'/make/batch/(\d+)', loc)
    bid = int(m.group(1)) if m else None
    say(bool(bid), '提交组卷', 'HTTP %d  %.1fs  批次=%s' % (r.status_code, dt, bid))
    if not bid:
        return

    # 5 结果页
    r, dt, n = call(s, 'get', '/make/batch/%d' % bid)
    pids = sorted({int(x) for x in re.findall(r'/make/paper/(\d+)', r.text)})
    say(r.status_code == 200 and len(pids) > 0, '结果页列出试卷',
        'HTTP %d  %.1fs  %d 份' % (r.status_code, dt, len(pids)))
    if not pids:
        return

    pid = pids[0]

    # 6 单份 docx
    r, dt, n = call(s, 'get', '/make/paper/%d/docx' % pid, retry=1)
    ok = r.status_code == 200 and r.content[:2] == b'PK' and len(r.content) > 8000
    say(ok, '下载学生版 Word', 'HTTP %d  %.1fs  %.0fKB' % (r.status_code, dt, len(r.content) / 1024))

    # 7 答案版
    r, dt, n = call(s, 'get', '/make/paper/%d/docx?ans=1' % pid, retry=1)
    ok = r.status_code == 200 and r.content[:2] == b'PK'
    say(ok, '下载答案版 Word', 'HTTP %d  %.1fs  %.0fKB' % (r.status_code, dt, len(r.content) / 1024))

    # 8 整包 zip
    r, dt, n = call(s, 'get', '/make/batch/%d/zip' % bid, retry=1)
    nz = 0
    ok = r.status_code == 200 and r.content[:2] == b'PK'
    if ok:
        try:
            z = zipfile.ZipFile(io.BytesIO(r.content))
            nz = len([x for x in z.namelist() if x.lower().endswith('.docx')])
        except Exception:
            ok = False
    say(ok, '打包下载全部', 'HTTP %d  %.1fs  %.1fMB  含 %d 个 docx' % (r.status_code, dt, len(r.content) / 1024 / 1024, nz))

    # 9 重复用码应被拒
    s2 = requests.Session()
    try:
        r2, dt, n = call(s2, 'post', '/redeem', data={'code': code}, allow_redirects=False)
        ok = not (r2.status_code == 302 and '/make' in r2.headers.get('Location', ''))
        say(ok, '同一卡密不能二次使用', 'HTTP %d' % r2.status_code)
    except Exception as e:
        say(False, '同一卡密不能二次使用', str(e)[:60])


try:
    main()
finally:
    n = cleanup()
    print('-' * 66)
    passed = sum(1 for _, ok, _ in rows if ok)
    print('共 %d 项：通过 %d，失败 %d' % (len(rows), passed, len(rows) - passed))
    print('已清理测试批次 %s（%d 个组卷批次）' % (BATCH, n))
