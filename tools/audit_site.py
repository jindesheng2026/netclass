# -*- coding: utf-8 -*-
"""全站路由巡检：匿名 / 学员 / 老师三种身份跑一遍 GET 路由，抓 500 与异常跳转。

用法：python tools/audit_site.py [BASE]
结果打印成表，失败项汇总在末尾。
"""
import os
import sys
import time
import sqlite3

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = 'aud' + str(int(time.time()))[-5:]
STU, TCH, PW = 'stu_' + TAG, 'tch_' + TAG, 'test1234'


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def pick_ids():
    c = conn()
    rid = c.execute("""SELECT r.id FROM resources r JOIN questions q ON q.resource_id=r.id
                       GROUP BY r.id ORDER BY COUNT(q.id) DESC LIMIT 1""").fetchone()
    qid = c.execute("SELECT id FROM questions ORDER BY id DESC LIMIT 1").fetchone()
    c.close()
    return (rid['id'] if rid else None), (qid['id'] if qid else None)


def make_users():
    c = conn()
    c.execute("DELETE FROM users WHERE username IN (?,?)", (STU, TCH))
    for un, nm, role in ((STU, '巡检学员', 'student'), (TCH, '巡检老师', 'teacher')):
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                     VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
                  (un, generate_password_hash(PW), nm, role, '八年级', '数学'))
    c.commit()
    uid = c.execute('SELECT id FROM users WHERE username=?', (STU,)).fetchone()['id']
    c.close()
    return uid


def cleanup():
    c = conn()
    uids = [r['id'] for r in c.execute('SELECT id FROM users WHERE username IN (?,?)', (STU, TCH))]
    if uids:
        q = ','.join('?' * len(uids))
        c.execute('DELETE FROM users WHERE id IN (%s)' % q, uids)
    c.execute("DELETE FROM redeem_codes WHERE batch='巡检'")
    c.commit()
    c.close()


def login(un):
    s = requests.Session()
    s.post(BASE + '/login', data={'username': un, 'password': PW}, timeout=60, allow_redirects=True)
    return s


def main():
    rid, qid = pick_ids()
    uid = make_users()
    print('BASE=%s rid=%s qid=%s uid=%s' % (BASE, rid, qid, uid))

    anon = requests.Session()
    stu = login(STU)
    tch = login(TCH)

    common = ['/', '/login', '/home', '/library', '/aids', '/drill', '/calc', '/challenge',
              '/topics', '/mistakes', '/history', '/plans', '/myplan', '/homework',
              '/account', '/practice/build', '/plan/calendar', '/api/topics']
    if rid:
        common += ['/paper/%d' % rid, '/paper/%d/answers' % rid]
    if qid:
        common += ['/q/%d' % qid, '/question/%d/edit' % qid]
    common += ['/q?kw=函数']

    seller = ['/redeem', '/make']           # 卡密侧
    teacher_only = ['/teacher', '/teacher/codes', '/teacher/codes.csv', '/teacher/users',
                    '/teacher/cond', '/teacher/cond.csv', '/teacher/gaps', '/teacher/gaps.csv',
                    '/teacher/cond_by_file.csv', '/plan/new']

    rows = []

    def run(who, sess, urls):
        for u in urls:
            try:
                r = sess.get(BASE + u, timeout=90, allow_redirects=True)
                rows.append((who, u, r.status_code, len(r.content), r.url.replace(BASE, '')))
            except Exception as e:
                rows.append((who, u, 'ERR', 0, str(e)[:60]))

    run('匿名', anon, common + seller + teacher_only)
    run('学员', stu, common + seller + teacher_only)
    run('老师', tch, common + seller + teacher_only)

    bad = []
    print('\n%-6s %-34s %-5s %-8s %s' % ('身份', '路径', '码', '字节', '最终地址'))
    for who, u, code, size, url in rows:
        flag = ''
        if code == 'ERR' or code >= 500:
            flag = '  <<< BAD'
            bad.append((who, u, code, url))
        elif code == 404:
            flag = '  <<< 404'
            bad.append((who, u, code, url))
        if flag or code != 200:
            print('%-6s %-34s %-5s %-8s %s%s' % (who, u, code, size, url, flag))

    print('\n共 %d 次请求，200 共 %d 次，异常 %d 个' %
          (len(rows), sum(1 for r in rows if r[2] == 200), len(bad)))
    for b in bad:
        print('  异常：', b)
    cleanup()
    return 0


if __name__ == '__main__':
    sys.exit(main())
