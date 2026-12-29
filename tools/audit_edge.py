# -*- coding: utf-8 -*-
"""边界与滥用：检索特殊字符、分页越界、路径穿越、题量参数极值

临时建 1 老师 + 1 学员，测完删。用法：python tools/audit_edge.py
"""
import os
import sqlite3
import sys
import time

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
PW = 'test123456'
T, S = 'edge_t', 'edge_s'
ok = fail = 0


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def timed(fn):
    t0 = time.time()
    r = fn()
    return r, time.time() - t0


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    ids = {}
    try:
        for un, role in ((T, 'teacher'), (S, 'student')):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                      ' VALUES(?,?,?,?,?,?,?,1,0)',
                      (un, generate_password_hash(PW), '边界' + un, role,
                       '八年级', '数学' if role == 'student' else '', '2026-12-03 23:50:00'))
            ids[un] = c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']
        c.commit()

        st = requests.Session()
        st.post(BASE + '/login', data={'username': T, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.71'}, timeout=20)
        ss = requests.Session()
        ss.post(BASE + '/login', data={'username': S, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.72'}, timeout=20)

        print('== 1. 检索特殊字符不炸')
        weird = ['', 'a', '%', '_', "'", '"', '\\', '%_%', "' OR 1=1--", "';DROP TABLE questions;--",
                 '<script>alert(1)</script>', 'x' * 500, '数学 八年级', '　']
        for w in weird:
            r, dt = timed(lambda: st.get(BASE + '/library', params={'q': w}, timeout=60))
            chk('library q=%r' % (w[:18] or '(空)'), r.status_code == 200 and dt < 5,
                '%d %.2fs' % (r.status_code, dt))
        for w in ('<script>alert(1)</script>', '%', "' OR 1=1--"):
            r = st.get(BASE + '/library', params={'q': w}, timeout=60)
            chk('检索词被转义 %r' % w[:12], '<script>alert(1)</script>' not in r.text)

        print('== 2. 分页与参数越界')
        for pg in ('0', '-1', 'abc', '999999', '1.5', ''):
            r, dt = timed(lambda: st.get(BASE + '/library', params={'page': pg}, timeout=60))
            chk('page=%r' % pg, r.status_code == 200 and dt < 5, '%d %.2fs' % (r.status_code, dt))
        r = st.get(BASE + '/library', params={'stage': '不存在', 'grade': '不存在', 'subject': '不存在',
                                             'category': '不存在', 'sz': 'xx'}, timeout=60)
        chk('全假筛选 200', r.status_code == 200)
        r = st.get(BASE + '/library', params={'internal': '1'}, timeout=60)
        chk('老师能看内部卷', r.status_code == 200)
        r = ss.get(BASE + '/library', params={'internal': '1'}, timeout=60)
        chk('学员加 internal 看不到内部卷', r.status_code == 200 and '内部' not in r.text[:200])

        print('== 3. 不存在的对象')
        for p in ('/q/999999999', '/paper/999999999', '/result/999999999',
                  '/exam/999999999', '/download/999999999', '/plan/999999999',
                  '/media/999999999/x.png', '/question/999999999/edit'):
            r, dt = timed(lambda: st.get(BASE + p, timeout=30))
            chk('%s' % p, r.status_code in (200, 302, 404), '%d %.2fs' % (r.status_code, dt))
        r = st.get(BASE + '/q', params={'id': 'abc'}, timeout=20)
        chk('/q?id=abc 不炸', r.status_code in (200, 302), str(r.status_code))
        r = st.get(BASE + '/media/1/../../app.py', timeout=20)
        chk('media 路径穿越 拦', r.status_code in (404, 308, 400), str(r.status_code))

        print('== 4. 题量参数极值（页面最大 30）')
        for n in ('0', '-5', '1', '500'):
            t0 = time.time()
            r = ss.post(BASE + '/exam/start/drill',
                        data={'grade': '八年级', 'subject': '数学', 'count': n}, allow_redirects=False, timeout=120)
            dt = time.time() - t0
            chk('drill count=%s' % n, r.status_code in (302, 400) and dt < 10,
                '%d %.2fs' % (r.status_code, dt))
            if r.status_code == 302 and '/practice/draft/' in (r.headers.get('Location') or ''):
                did = int(r.headers['Location'].rstrip('/').split('/')[-1])
                d = c.execute('SELECT question_ids FROM paper_drafts WHERE id=?', (did,)).fetchone()
                if d:
                    import json
                    k = len(json.loads(d['question_ids']))
                    if n == '500':
                        chk('count=500 被限制', k <= 60, '实际 %d 题' % k)
                    c.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
                    c.commit()

        print('== 5. 组卷配额极值')
        r, dt = timed(lambda: ss.post(BASE + '/practice/build',
                                      data={'grade': '八年级', 'subject': '数学', 'choice': '99',
                                            'fill': '99', 'calc': '99', 'solve': '99'},
                                      allow_redirects=False, timeout=120))
        chk('配额 99 被夹到 20', r.status_code == 302 and dt < 20, '%d %.2fs' % (r.status_code, dt))
        loc = r.headers.get('Location') or ''
        if '/practice/draft/' in loc:
            did = int(loc.rstrip('/').split('/')[-1])
            cfg = c.execute('SELECT config FROM paper_drafts WHERE id=?', (did,)).fetchone()['config']
            chk('入库配额 <=20', all(v <= 20 for v in __import__('json').loads(cfg).values()), cfg)
            c.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
            c.commit()

        print('== 6. 搜索接口')
        r, dt = timed(lambda: st.get(BASE + '/api/topics', params={'grade': '八年级', 'subject': '数学'}, timeout=30))
        chk('topics 接口', r.status_code == 200 and dt < 5, '%.2fs' % dt)
        r = st.get(BASE + '/api/topics', params={'grade': "'", 'subject': "'"}, timeout=30)
        chk('topics 注入串不炸', r.status_code in (200, 400), str(r.status_code))

    finally:
        uid = list(ids.values())
        q = ','.join('?' * len(uid)) if uid else '0'
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % q, uid)
        c.execute("DELETE FROM users WHERE username IN (?,?)", (T, S))
        c.commit()
        c.close()
        print('\n清理完成')
    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
