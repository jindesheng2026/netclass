# -*- coding: utf-8 -*-
"""发布前冒烟测试：交易全链路 + 试卷内容校验 + 并发压测。

用法：
    python tools/test_release.py            # 全跑（约 3 分钟）
    python tools/test_release.py --no-load  # 跳过并发压测
    python tools/test_release.py --clean 批号前缀   # 清理某批测试数据

测试自己发码、自己用码，批次统一以 TEST 开头，不会碰真实卡密。
"""
import sys
import os
import re
import io
import csv
import json
import time
import zipfile
import sqlite3
import threading
import subprocess
from datetime import datetime

import requests

# 公网链路（Cloudflare 隧道）延迟高时，把过小的超时统一抬高
_MIN_TO = float(os.environ.get('JIN_MIN_TIMEOUT', '0') or 0)
if _MIN_TO > 0:
    _orig_request = requests.Session.request

    def _patched_request(self, method, url, **kw):
        t = kw.get('timeout')
        if t is None:
            kw['timeout'] = _MIN_TO
        elif isinstance(t, tuple):
            kw['timeout'] = tuple(max(float(x), _MIN_TO) for x in t)
        elif isinstance(t, (int, float)) and t < _MIN_TO:
            kw['timeout'] = _MIN_TO
        return _orig_request(self, method, url, **kw)

    requests.Session.request = _patched_request

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
BASE = os.environ.get('JIN_BASE', 'http://127.0.0.1:8000').rstrip('/')
GUARD = 'teacher'
GUARD_PW = 'teacher123'
STAMP = datetime.now().strftime('%m%d%H%M%S')
BATCH = 'TEST' + STAMP
OUTDIR = os.path.join(ROOT, 'data', 'export')

results = []   # (级别, 项目, 是否通过, 说明)


def add(level, item, ok, note=''):
    results.append((level, item, ok, note))
    print('  [%s] %s %s %s' % ('通过' if ok else '不通过', item, '' if ok else '←', note))


def q(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def login_teacher():
    s = requests.Session()
    r = s.post(BASE + '/login', data={'username': GUARD, 'password': GUARD_PW},
               allow_redirects=False, timeout=20)
    return s, r.status_code in (301, 302)


def _make_codes_direct(n, grade='七年级', quota=1):
    """后台密码改过之后，测试脚本不再硬闯登录：直接写库造测试码。
    这批码带 TEST 前缀批次，测完用 --clean 清掉。"""
    import random
    con = sqlite3.connect(DB)
    codes = []
    for _ in range(n):
        while True:
            d = ''.join(random.choice('0123456789') for _ in range(12))
            if not con.execute('SELECT 1 FROM redeem_codes WHERE code_key=?', (d,)).fetchone():
                break
        code = '%s %s %s' % (d[:4], d[4:8], d[8:])
        con.execute('''INSERT INTO redeem_codes(code,code_key,grade,quota,status,batch,created_at)
                       VALUES(?,?,?,?,'unused',?,?)''',
                    (code, d, grade, quota, BATCH, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        codes.append(code)
    con.commit()
    con.close()
    return codes


def issue_codes(n, grade='七年级', quota=1):
    """优先走后台发码接口（顺带验这条链路）；后台密码已改则直接造码。"""
    s, ok = login_teacher()
    if not ok:
        return None, _make_codes_direct(n, grade, quota)
    s.post(BASE + '/teacher/codes',
           data={'n': n, 'grade': grade, 'quota': quota, 'batch': BATCH}, timeout=60)
    rows = q('SELECT code, code_key FROM redeem_codes WHERE batch=? ORDER BY id', (BATCH,))
    return s, [r['code'] for r in rows]


def parse_bid(resp):
    loc = resp.headers.get('Location', '')
    m = re.search(r'/make/batch/(\d+)', loc)
    return int(m.group(1)) if m else None


def full_chain(code, city='深圳', edition='北师大版', grade='七年级', term='上册', diff='中'):
    """一个码走完：输码 → 组卷 → 预览 → docx → 答案版 → 打包"""
    s = requests.Session()
    t0 = time.time()
    step = {}

    r = s.post(BASE + '/redeem', data={'code': code}, allow_redirects=False, timeout=30)
    step['输码'] = r.status_code == 302 and '/make' in r.headers.get('Location', '')
    if not step['输码']:
        return {'ok': False, 'step': step, 'sec': time.time() - t0, 'bid': None}

    r = s.post(BASE + '/make/go',
               data={'grade': grade, 'term': term, 'subject': '数学', 'city': city,
                     'edition': edition, 'diff': diff,
                     'unit': '1', 'mid': '1', 'final': '1'},
               allow_redirects=False, timeout=240)
    bid = parse_bid(r)
    step['组卷'] = bool(bid)
    if not bid:
        return {'ok': False, 'step': step, 'sec': time.time() - t0, 'bid': None, 'body': r.text[:200]}

    r = s.get(BASE + '/make/batch/%d' % bid, timeout=60)
    pids = sorted({int(x) for x in re.findall(r'/make/paper/(\d+)', r.text)})
    step['结果页'] = r.status_code == 200 and len(pids) > 0

    if pids:
        pid = pids[0]
        r1 = s.get(BASE + '/make/paper/%d' % pid, timeout=60)
        step['预览'] = r1.status_code == 200

        r2 = s.get(BASE + '/make/paper/%d/docx' % pid, timeout=120)
        step['docx'] = r2.status_code == 200 and r2.content[:2] == b'PK' and len(r2.content) > 8000

        r3 = s.get(BASE + '/make/paper/%d/docx?ans=1' % pid, timeout=120)
        step['答案版'] = r3.status_code == 200 and r3.content[:2] == b'PK'

    r4 = s.get(BASE + '/make/batch/%d/zip' % bid, timeout=300)
    n_zip = 0
    bad_docx = 0
    if r4.status_code == 200 and r4.content[:2] == b'PK':
        try:
            z = zipfile.ZipFile(io.BytesIO(r4.content))
            names = [n for n in z.namelist() if n.lower().endswith('.docx')]
            n_zip = len(names)
            for nm in names[:3]:
                try:
                    import docx as _dx
                    _dx.Document(io.BytesIO(z.read(nm)))
                except Exception:
                    bad_docx += 1
        except Exception as e:
            step['zip_err'] = str(e)[:80]
    npapers = len(q('SELECT id FROM make_papers WHERE batch_id=?', (bid,)))
    step['打包'] = n_zip == npapers and npapers > 0 and bad_docx == 0

    return {'ok': all(step.values()), 'step': step, 'sec': time.time() - t0,
            'bid': bid, 'npapers': npapers, 'nzip': n_zip, 'bad_docx': bad_docx}


# ---------------- 试卷内容校验 ----------------

LEAK = re.compile(r'【\s*(?:思路点拨|解题过程|考点|分析|解答|详解|点睛|点评|答案|小问)\s*】'
                  r'|思路解析|名师详解|答案[:：]|分析[:：]|考点[:：]')
IMG = re.compile(r'【IMG:[^】]*】')
HOLE = re.compile(r'[\u4e00-\u9fa5，、]\s{2,}[\u4e00-\u9fa5，、]')
MARK = re.compile(r'[①②③④⑤]')


def net(x):
    return len(IMG.sub('', str(x)).strip())


def check_papers(bid, grade, term, edition):
    """按 25 题 / 100 分 / 无重复 / 选项干净 / 题干不空洞 / 有答案 逐项验"""
    ps = q('SELECT * FROM make_papers WHERE batch_id=? ORDER BY seq', (bid,))
    if not ps:
        return {'ok': False, 'err': '数据库里没有这一批试卷'}
    rep = {'papers': len(ps), 'nq': [], 'score': [], 'dup': 0, 'opt_bad': [],
           'hole': 0, 'noans': 0, 'kind_order': 0}

    def load(ids):
        if not ids:
            return {}
        marks = ','.join('?' * len(ids))
        return {r['id']: r for r in q('SELECT * FROM questions WHERE id IN (%s)' % marks, tuple(ids))}

    for p in ps:
        ids = json.loads(p['question_ids'] or '[]')
        rep['nq'].append(len(ids))
        rep['score'].append(p['total_score'] or 0)
        kinds = []
        if len(ids) != len(set(ids)):
            rep['dup'] += 1
        qm = load(list(set(ids)))
        for qi in ids:
            r = qm.get(qi)
            if not r:
                continue
            st = r['stem'] or ''
            kinds.append(r['qtype'])
            if r['qtype'] in ('choice', 'multi'):
                try:
                    ol = json.loads(r['options'] or '[]')
                except Exception:
                    ol = []
                if not (3 <= len(ol) <= 6) or max((net(x) for x in ol), default=0) > 80 \
                        or LEAK.search(' '.join(str(x) for x in ol)):
                    rep['opt_bad'].append(qi)
            if len(HOLE.findall(IMG.sub('▣', st))) >= 2:
                rep['hole'] += 1
            a = (r['answer'] or '').strip()
            if not a or a in ('见解析', '略', '答案见解析'):
                rep['noans'] += 1

    rep['ok'] = (all(n == 25 for n in rep['nq'])
                 and all(s == 100 for s in rep['score'])
                 and rep['dup'] == 0 and not rep['opt_bad'] and rep['hole'] == 0)
    return rep


def mem_mb():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe', '/FO', 'CSV'],
                             capture_output=True, text=True, timeout=10).stdout
        tot = 0
        for line in out.splitlines()[1:]:
            parts = [x.strip('"') for x in line.split('","')]
            if len(parts) >= 5:
                tot += int(parts[4].replace(',', '').replace(' K', '').strip() or 0)
        return tot // 1024
    except Exception:
        return -1


def peak_mem(stop, box, interval=0.5):
    while not stop.is_set():
        m = mem_mb()
        if m > box['peak']:
            box['peak'] = m
        time.sleep(interval)


def main():
    print('=' * 66)
    print('发布冒烟测试  %s   批次 %s' % (datetime.now().strftime('%Y-%m-%d %H:%M'), BATCH))
    print('=' * 66)

    print('\n【0】服务存活与入口可达')
    try:
        r = requests.get(BASE + '/redeem', timeout=15)
        add('P0', '首页 200', r.status_code == 200, 'HTTP %d' % r.status_code)
    except Exception as e:
        add('P0', '首页 200', False, str(e)[:80])
        return

    try:
        r = requests.get('http://192.168.3.12:8000/redeem', timeout=10)
        add('P1', '局域网地址可达', r.status_code == 200, '192.168.3.12:8000 → %d' % r.status_code)
    except Exception as e:
        add('P1', '局域网地址可达', False, str(e)[:60])

    wx_ua = ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
             '(KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49')
    try:
        r = requests.get(BASE + '/redeem', headers={'User-Agent': wx_ua}, timeout=15)
        add('P1', '微信内打开输码页', r.status_code == 200 and 'viewport' in r.text,
            '%d 字节%s' % (len(r.text), '，含 viewport' if 'viewport' in r.text else '，缺 viewport'))
    except Exception as e:
        add('P1', '微信内打开输码页', False, str(e)[:60])

    print('\n【1】发码')
    s, codes = issue_codes(12)
    if s is None:
        add('P1', '后台登录（密码已改，跳过）', True, '直接写库造测试码，不影响卡密链路')
    add('P0', '准备测试码 12 个', len(codes) == 12, '实际 %d 个' % len(codes))
    if len(codes) < 5:
        print('发码失败，后续跳过')
        return
    code_ok, code2, code3 = codes[0], codes[1], codes[2]

    print('\n【2】交易全链路（深圳·北师大 七上·中，勾全部）')
    r1 = full_chain(code_ok)
    for k, v in r1['step'].items():
        add('P0', '链路·' + k, v)
    add('P0', '全链路完成', r1['ok'], '%.1fs / %d 份 / zip %d 个' % (r1['sec'], r1.get('npapers') or 0, r1.get('nzip') or 0))

    print('\n【3】错误输入矩阵')
    cases = [
        ('错码', '1234 5678 9012', False),
        ('已用码', code_ok, True),           # code_ok 次数已用完：仍允许进来看历史卷，只是不能再生成
        ('无空格', code2.replace(' ', ''), True),
        ('带横线', code3.replace(' ', '-'), True),
        ('少一位', code2.replace(' ', '')[:-1], False),
        ('空输入', '', False),
        ('中文', '卡密卡密卡密', False),
    ]
    for name, val, expect_ok in cases:
        s2 = requests.Session()
        r = s2.post(BASE + '/redeem', data={'code': val}, allow_redirects=False, timeout=30)
        passed = (r.status_code == 302)
        add('P0' if expect_ok else 'P1', '输码·' + name, passed == expect_ok,
            '302 进了组卷页' if passed else '被拒绝')

    s2 = requests.Session()
    r = s2.post(BASE + '/redeem', data={'code': code_ok}, timeout=30, allow_redirects=True)
    add('P1', '用完的码明确提示', '生成次数已经用完' in r.text)
    add('P1', '用完的码能找回历史卷', '我生成过的卷' in r.text)

    print('\n【4】试卷内容校验（第 2 步生成的那批）')
    if r1.get('bid'):
        rep = check_papers(r1['bid'], '七年级', '上册', '北师大版')
        if 'err' in rep:
            add('P0', '内容校验', False, rep['err'])
        else:
            add('P0', '每份 25 题', all(n == 25 for n in rep['nq']), '份数 %d，题数集 %s' % (rep['papers'], sorted(set(rep['nq']))))
            add('P0', '每份满分 100', all(x == 100 for x in rep['score']), '分值集 %s' % sorted(set(rep['score'])))
            add('P0', '同卷无重复题', rep['dup'] == 0, '重复 %d 份' % rep['dup'])
            add('P0', '选择题选项干净', not rep['opt_bad'], '问题题 %d 道 %s' % (len(rep['opt_bad']), rep['opt_bad'][:3]))
            add('P1', '题干无公式空洞', rep['hole'] == 0, '空洞题 %d 道' % rep['hole'])
            add('P1', '答案非占位', rep['noans'] == 0, '占位 %d 道' % rep['noans'])
    else:
        add('P0', '内容校验', False, '第 2 步没生成批次')

    if '--no-load' in sys.argv:
        print('\n（已跳过并发压测）')
    else:
        print('\n【5】并发组卷（8 人同时下同一套配置）')
        c8 = codes[3:11]
        if len(c8) < 8:
            add('P0', '并发准备', False, '码不够：%d' % len(c8))
        else:
            stop = threading.Event()
            box = {'peak': 0}
            base_mem = mem_mb()
            th = threading.Thread(target=peak_mem, args=(stop, box), daemon=True)
            th.start()
            out = []
            lock = threading.Lock()

            def worker(code):
                t = time.time()
                try:
                    r = full_chain(code)
                    rec = (r['ok'], time.time() - t, r.get('bid'))
                except Exception as e:
                    rec = (False, time.time() - t, str(e)[:60])
                with lock:
                    out.append(rec)

            t0 = time.time()
            ts = [threading.Thread(target=worker, args=(c,)) for c in c8]
            [t.start() for t in ts]
            [t.join() for t in ts]
            wall = time.time() - t0
            stop.set()
            th.join(timeout=2)

            secs = [x[1] for x in out]
            oks = [x for x in out if x[0]]
            add('P0', '并发 8 全部成功', len(oks) == 8, '%d/8 成功' % len(oks))
            add('P0', '并发总耗时', wall < 120, '墙钟 %.1fs（单份 %.1fs）' % (wall, max(secs)))
            add('P0', '单请求最慢', max(secs) < 90, '最慢 %.1fs，平均 %.1fs' % (max(secs), sum(secs) / len(secs)))
            add('P1', '内存峰值', box['peak'] < 3500, '峰值 %d MB（基线 %d MB）' % (box['peak'], base_mem))

    print('\n【6】越权访问（换一个没有用码的 session 去开别人的批次）')
    if r1.get('bid'):
        sx = requests.Session()
        rx = sx.get(BASE + '/make/batch/%d' % r1['bid'], allow_redirects=False, timeout=20)
        blocked = rx.status_code in (302, 403, 404)
        add('P0', '别人打不开我的批次', blocked, 'HTTP %d' % rx.status_code)

    print('\n' + '=' * 66)
    p0f = [x for x in results if x[0] == 'P0' and not x[2]]
    p1f = [x for x in results if x[0] == 'P1' and not x[2]]
    print('共 %d 项：通过 %d，P0 失败 %d，P1 失败 %d'
          % (len(results), len([x for x in results if x[2]]), len(p0f), len(p1f)))
    for x in p0f:
        print('  ✗ P0 %s  %s' % (x[1], x[3]))
    for x in p1f:
        print('  ✗ P1 %s  %s' % (x[1], x[3]))

    os.makedirs(OUTDIR, exist_ok=True)
    md = os.path.join(OUTDIR, '发布测试报告_%s.md' % STAMP)
    with open(md, 'w', encoding='utf-8') as f:
        f.write('# 发布冒烟测试报告\n\n- 时间：%s\n- 批次：%s\n- 结论：%s\n\n'
                % (datetime.now().strftime('%Y-%m-%d %H:%M'), BATCH,
                   '全部通过' if not p0f else '存在 P0 失败，不可发布'))
        f.write('| 级别 | 项目 | 结果 | 说明 |\n|---|---|---|---|\n')
        for lv, item, ok, note in results:
            f.write('| %s | %s | %s | %s |\n' % (lv, item, '通过' if ok else '**不通过**', note))
    print('\n报告：%s' % md)
    if os.environ.get('JIN_KEEP_TEST_DATA') == '1':
        print('本次测试数据批次：%s（已保留，清理：python tools/test_release.py --clean %s）' % (BATCH, BATCH))
    else:
        print('\n自动清理测试数据（要保留请设 JIN_KEEP_TEST_DATA=1）')
        clean(BATCH)


def clean(prefix):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    codes = con.execute('SELECT * FROM redeem_codes WHERE batch LIKE ?', (prefix + '%',)).fetchall()
    ids = [c['id'] for c in codes]
    bids = []
    if ids:
        marks = ','.join('?' * len(ids))
        bids = [r['id'] for r in con.execute(
            'SELECT id FROM make_batches WHERE code_id IN (%s)' % marks, tuple(ids))]
    # 先备份再删
    path = os.path.join(OUTDIR, '测试数据_%s.csv' % prefix)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['type', 'id', 'code', 'batch'])
        for c in codes:
            w.writerow(['code', c['id'], c['code'], c['batch']])
        for b in bids:
            w.writerow(['batch', b, '', ''])
    con.executemany('DELETE FROM make_papers WHERE batch_id=?', [(b,) for b in bids])
    con.executemany('DELETE FROM make_batches WHERE id=?', [(b,) for b in bids])
    con.executemany('DELETE FROM redeem_codes WHERE id=?', [(i,) for i in ids])
    con.commit()
    print('已清理 %d 个测试码、%d 个批次（备份 %s）' % (len(ids), len(bids), path))


if __name__ == '__main__':
    if '--clean' in sys.argv:
        clean(sys.argv[sys.argv.index('--clean') + 1])
    else:
        main()
