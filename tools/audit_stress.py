# -*- coding: utf-8 -*-
"""并发写压力：30 人同时组卷 / 同时开考 / 读写下混跑，看会不会出锁和串数据

用法：python tools/audit_stress.py [BASE]
"""
import concurrent.futures as cf
import os
import sqlite3
import sys
import threading
import time

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
PW = 'test1234'
PREFIX = 'st_' + TAG + '_'
N = 30

ok = fail = 0
bad = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        bad.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def conn():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    return c


def cleanup():
    c = conn()
    ids = [r['id'] for r in c.execute("SELECT id FROM users WHERE username GLOB 'st_*'")]
    if ids:
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM homework WHERE student_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM plans WHERE student_id IN (%s)' % ph, ids)
        ex = [x[0] for x in c.execute('SELECT id FROM exams WHERE user_id IN (%s)' % ph, ids)]
        for e in ex:
            c.execute('DELETE FROM answers WHERE exam_id=?', (e,))
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % ph, ids)
        c.commit()
    n = c.execute("SELECT COUNT(*) c FROM users WHERE username GLOB 'st_*'").fetchone()['c']
    c.close()
    print('  清掉 %d 个测试账号，残留 %d' % (len(ids), n))


def login(un):
    s = requests.Session()
    s.post(BASE + '/login', data={'username': un, 'password': PW}, timeout=60)
    return s


def main():
    # 记录服务端 err 日志当前长度：只检查本轮新增的内容
    import glob
    err_offsets = {}
    for f in glob.glob(os.path.join(ROOT, 'data', '_srv_err*.log')):
        try:
            err_offsets[f] = os.path.getsize(f)
        except Exception:
            err_offsets[f] = 0
    c = conn()
    c.execute("DELETE FROM users WHERE username GLOB 'st_*'")
    pw = generate_password_hash(PW)
    for i in range(N):
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                     VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
                  ('%s%d' % (PREFIX, i), pw, '压测%d' % i, 'student', '九年级', '数学'))
    c.commit()
    c.close()
    print('已建 %d 个学员账号' % N)

    sessions = [login('%s%d' % (PREFIX, i)) for i in range(N)]
    chk('%d 人全部登录成功' % N, all(s.cookies for s in sessions))

    print('\n1) %d 人并发组卷（写 paper_drafts）' % N)
    res = []
    lock = threading.Lock()

    def build(i):
        t0 = time.time()
        try:
            r = sessions[i].post(BASE + '/practice/build',
                                 data={'grade': '九年级', 'subject': '数学',
                                       'choice': '8', 'fill': '4', 'calc': '2', 'solve': '4'},
                                 timeout=180, allow_redirects=False)
            with lock:
                res.append((i, r.status_code, r.headers.get('Location', '')))
        except Exception as e:
            with lock:
                res.append((i, 'EXC:%s' % type(e).__name__, ''))
        return time.time() - t0

    t0 = time.time()
    ex_before = conn().execute('SELECT COUNT(*) FROM exams').fetchone()[0]
    with cf.ThreadPoolExecutor(max_workers=N) as ex:
        spans = list(ex.map(build, range(N)))
    dt = time.time() - t0
    codes = {}
    for _, cd, _l in res:
        codes[cd] = codes.get(cd, 0) + 1
    print('  耗时 %.1fs，状态分布 %s' % (dt, codes))
    print('  跳转样例 %s' % [l for _, _, l in res[:3]])
    chk('全部成功跳转', all(cd == 302 for _, cd, _l in res), str(codes))
    chk('没有 500', 500 not in codes, '')
    chk('单请求最慢 < 20s', max(spans) < 20, '%.1fs' % max(spans))

    c = conn()
    n_draft = c.execute("SELECT COUNT(*) FROM paper_drafts WHERE user_id IN "
                        "(SELECT id FROM users WHERE username GLOB 'st_*')").fetchone()[0]
    ex_after = c.execute('SELECT COUNT(*) FROM exams').fetchone()[0]
    own = c.execute("SELECT COUNT(*) FROM exams WHERE user_id IN "
                    "(SELECT id FROM users WHERE username GLOB 'st_*')").fetchone()[0]
    c.close()
    print('  草稿 %d 份，考试 +%d 场（其中本人 %d 场）' % (n_draft, ex_after - ex_before, own))
    chk('每人产出一份（草稿或考试）', (n_draft + own) == N, '草稿 %d + 考试 %d' % (n_draft, own))
    chk('没有多建（不超过 %d）' % N, (n_draft + own) <= N, '')

    print('\n2) %d 人并发开考同一张卷（写 exams + answers）' % N)
    rid = conn().execute("""SELECT r.id FROM resources r WHERE r.dup_of IS NULL AND r.answer_count>=10
                            ORDER BY r.id DESC LIMIT 1""").fetchone()[0]
    res2 = []

    def start_exam(i):
        try:
            r = sessions[i].post(BASE + '/exam/start/paper/%d' % rid, timeout=180, allow_redirects=False)
            with lock:
                res2.append((i, r.status_code, r.headers.get('Location', '')))
        except Exception as e:
            with lock:
                res2.append((i, 'EXC:%s' % type(e).__name__, ''))

    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=N) as ex:
        list(ex.map(start_exam, range(N)))
    print('  耗时 %.1fs' % (time.time() - t0))
    c2 = {}
    for _, cd, _l in res2:
        c2[cd] = c2.get(cd, 0) + 1
    chk('全部开考成功', all(cd == 302 for _, cd, _l in res2), str(c2))
    eids = [l.rsplit('/', 1)[-1] for _, cd, l in res2 if cd == 302]
    chk('拿到 %d 个不同考试号' % len(eids), len(set(eids)) == len(eids), '%d 个' % len(set(eids)))

    c = conn()
    n_ex = c.execute("SELECT COUNT(*) FROM exams WHERE id IN (%s)" % ','.join(eids)).fetchone()[0] if eids else 0
    n_ans = c.execute("SELECT COUNT(*) FROM answers WHERE exam_id IN (%s)" % ','.join(eids)).fetchone()[0] if eids else 0
    c.close()
    chk('考试记录都落库', n_ex == len(eids), '%d/%d' % (n_ex, len(eids)))
    chk('答题记录非空', n_ans >= len(eids), '%d 条' % n_ans)

    print('\n3) 读写下混跑：10 人交卷 + 20 人翻资料库')
    mix_err = []
    active = eids[:10]

    def submit(eid):
        try:
            r = sessions[0].post(BASE + '/exam/%s/submit' % eid, data={}, timeout=180,
                                 allow_redirects=False)
            # 换人交：用该考试所属学员的会话更准，这里只要不 5xx 即可
            if r.status_code >= 500:
                mix_err.append(('submit', eid, r.status_code))
        except Exception as e:
            mix_err.append(('submit', eid, type(e).__name__))

    def browse(i):
        try:
            r = sessions[i].get(BASE + '/library', params={'page': i + 1}, timeout=180)
            if r.status_code != 200:
                mix_err.append(('browse', i, r.status_code))
        except Exception as e:
            mix_err.append(('browse', i, type(e).__name__))

    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=30) as ex:
        fs = [ex.submit(submit, e) for e in active] + [ex.submit(browse, i) for i in range(20)]
        for f in fs:
            f.result()
    print('  耗时 %.1fs' % (time.time() - t0))
    chk('混跑无 5xx/异常', not mix_err, str(mix_err[:5]))

    print('\n4) 服务端日志里有没有锁错误')
    # 只统计本次运行期间新增的日志：日志按天切分（_srv_err_YYYYMMDD.log），
    # 读整个文件会把历史遗留的锁错误算到这一轮头上
    txt = ''
    for f, off in err_offsets.items():
        try:
            with open(f, encoding='utf-8', errors='ignore') as fh:
                fh.seek(off)
                txt += fh.read()
        except Exception:
            pass
    chk('无 database is locked', 'database is locked' not in txt,
        '出现 %d 次' % txt.count('database is locked') if 'database is locked' in txt else '')
    chk('无 Traceback', 'Traceback' not in txt,
        '出现 %d 次' % txt.count('Traceback') if 'Traceback' in txt else '')

    print('\n清理')
    cleanup()
    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    try:
        rc = main()
    finally:
        try:
            cleanup()
        except Exception as e:
            print('  [!!] 清理失败：%s' % e)
    sys.exit(rc)
