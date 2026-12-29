# -*- coding: utf-8 -*-
"""性能与容量巡检：95 万题、6 万资源下的响应时间拐点

用法：python tools/audit_perf.py [BASE]
"""
import os
import sqlite3
import sys
import time

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
PW = 'test1234'
T = 'pf_t_' + TAG

ok = fail = 0
bad = []
SLOW = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        bad.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def timed(label, fn, limit=3.0):
    t0 = time.time()
    r = fn()
    dt = time.time() - t0
    chk('%s %.2fs' % (label, dt), r.status_code == 200 and dt < limit,
        '%d 码' % r.status_code if r.status_code != 200 else ('超过 %.0fs' % limit if dt >= limit else ''))
    if dt >= 1.0:
        SLOW.append((label, round(dt, 2)))
    return r, dt


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def cleanup():
    c = conn()
    ids = [r['id'] for r in c.execute("SELECT id FROM users WHERE username GLOB 'pf_*'")]
    if ids:
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
        ex = [x[0] for x in c.execute('SELECT id FROM exams WHERE user_id IN (%s)' % ph, ids)]
        for e in ex:
            c.execute('DELETE FROM answers WHERE exam_id=?', (e,))
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % ph, ids)
        c.commit()
    n = c.execute("SELECT COUNT(*) c FROM users WHERE username GLOB 'pf_*'").fetchone()['c']
    c.close()
    print('  清掉 %d 个测试账号，残留 %d' % (len(ids), n))


def main():
    c = conn()
    c.execute('DELETE FROM users WHERE username=?', (T,))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
              (T, generate_password_hash(PW), '性能老师', 'teacher', '九年级', '数学'))
    c.commit()
    c.close()

    s = requests.Session()
    s.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)

    print('1) 首屏与主列表')
    timed('首页 /', lambda: s.get(BASE + '/', timeout=120))
    timed('学习台 /home', lambda: s.get(BASE + '/home', timeout=120))
    timed('老师看板 /teacher', lambda: s.get(BASE + '/teacher', timeout=120))

    print('\n2) 资料库分页（6 万卷 / 1600+ 页）')
    for pg in (1, 10, 200, 800, 1626):
        timed('资料库第 %d 页' % pg, lambda p=pg: s.get(BASE + '/library', params={'page': p}, timeout=180), limit=4.0)

    print('\n3) 检索')
    timed('关键词检索「二次函数」', lambda: s.get(BASE + '/library', params={'q': '二次函数'}, timeout=180), limit=6.0)
    timed('按年级学科筛（九年级数学）',
          lambda: s.get(BASE + '/library', params={'grade': '九年级', 'subject': '数学'}, timeout=180), limit=8.0)

    print('\n4) 单卷与单题')
    rid = conn().execute('SELECT id FROM resources WHERE dup_of IS NULL ORDER BY id LIMIT 1').fetchone()[0]
    timed('试卷详情 /paper/%d' % rid, lambda: s.get(BASE + '/paper/%d' % rid, timeout=180), limit=6.0)
    qid = conn().execute('SELECT id FROM questions ORDER BY id LIMIT 1').fetchone()[0]
    timed('单题 /q/%d' % qid, lambda: s.get(BASE + '/q/%d' % qid, timeout=120))

    print('\n5) 组卷与导出')
    timed('组卷页 /practice/build', lambda: s.get(BASE + '/practice/build', timeout=120))
    r, dt = timed('专项组卷 20 题 POST', lambda: s.post(BASE + '/practice/build',
                                                       data={'grade': '九年级', 'subject': '数学',
                                                             'choice': '10', 'fill': '6',
                                                             'calc': '2', 'solve': '2'},
                                                       timeout=240), limit=25.0)
    paper_url = r.url
    if '/practice/' in paper_url or 'draft' in paper_url:
        timed('组卷结果页', lambda: s.get(paper_url, timeout=120), limit=6.0)
    timed('导出整卷 Word', lambda: s.post(BASE + '/export/paper/%d' % rid, timeout=300), limit=40.0)

    print('\n6) 学情与报表')
    timed('学情 /teacher/gaps（首次，未命中缓存）',
          lambda: s.get(BASE + '/teacher/gaps', timeout=180), limit=10.0)
    timed('学情 /teacher/gaps（二次，命中缓存）',
          lambda: s.get(BASE + '/teacher/gaps', timeout=180), limit=5.0)
    timed('缺条件题 /teacher/cond', lambda: s.get(BASE + '/teacher/cond', timeout=180), limit=8.0)
    timed('待补答案清单 CSV', lambda: s.get(BASE + '/teacher/gaps.csv', timeout=180), limit=15.0)

    print('\n7) 库体积')
    c = conn()
    for t in ('questions', 'resources', 'exams', 'answers', 'users'):
        n = c.execute('SELECT COUNT(*) FROM %s' % t).fetchone()[0]
        print('  %-10s %8d 行' % (t, n))
    c.close()
    mb = os.path.getsize(DB) / 1048576.0
    print('  数据库文件 %.0f MB' % mb)

    print('\n清理')
    cleanup()
    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    if SLOW:
        print('  慢请求（>=1s）：', SLOW)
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
