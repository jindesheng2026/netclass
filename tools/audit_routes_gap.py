# -*- coding: utf-8 -*-
"""补齐「此前审计脚本没打过的路由」：冒烟探测，重点看有没有 500。

覆盖 16 条之前未被任何 audit_*.py 请求过的路由，按 未登录 / 老师 / 学员 三种身份各打一遍。
判定：HTTP 500 / 连接异常 = 失败；200/302/400/403/404/405 均视为「路由活着且按预期拦或校验」。
临时建账号，跑完删。
"""
import json
import os
import sqlite3
import sys

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
PW = 'test123456'
T, S = 'gap_t', 'gap_s'
ok = fail = 0
rows = []


def chk(name, code, want=None):
    global ok, fail
    good = code not in (500, 599)
    if want and code in want:
        good = True
    if good:
        ok += 1
    else:
        fail += 1
    rows.append((name, code, 'OK' if good else 'FAIL'))
    print('  [%s] %-44s %s' % ('OK' if good else 'NG', name, code))


def hit(sess, method, path, **kw):
    try:
        r = sess.request(method, BASE + path, allow_redirects=False, timeout=30, **kw)
        return r.status_code
    except Exception as e:
        print('     ! %s %s' % (type(e).__name__, e))
        return 599


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    ids = {}
    try:
        for un, role in ((T, 'teacher'), (S, 'student')):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                      ' VALUES(?,?,?,?,?,?,?,1,0)',
                      (un, generate_password_hash(PW), '补测' + un, role,
                       '八年级' if role == 'student' else '八年级',
                       '数学' if role == 'student' else '', '2026-12-04 10:00:00'))
            ids[un] = c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']
        c.commit()

        rid = c.execute("""SELECT r.id FROM resources r WHERE r.dup_of IS NULL AND r.parse_status='parsed'
                           AND r.question_count>=10 AND EXISTS
                           (SELECT 1 FROM questions q WHERE q.resource_id=r.id) LIMIT 1""").fetchone()['id']
        qid = c.execute("SELECT id FROM questions WHERE resource_id=? LIMIT 1", (rid,)).fetchone()['id']
        c.execute("INSERT INTO exams(user_id,kind,title,stage,grade,subject,question_ids,total_score,duration,"
                  "created_at,submitted_at,score,auto_score,status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,'done')",
                  (ids[S], 'paper', '补测卷', '初中', '八年级', '数学',
                   json.dumps([qid]), 100, 30, '2026-12-04 09:00:00', '2026-12-04 09:20:00', 80, 80))
        eid = c.execute('SELECT MAX(id) FROM exams WHERE user_id=?', (ids[S],)).fetchone()[0]
        c.commit()
        print('资源 %s 题 %s 考试 %s' % (rid, qid, eid))

        anon = requests.Session()
        ts = requests.Session()
        ts.post(BASE + '/login', data={'username': T, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.11'}, allow_redirects=False, timeout=20)
        ss = requests.Session()
        ss.post(BASE + '/login', data={'username': S, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.12'}, allow_redirects=False, timeout=20)

        print('\n1) 匿名')
        chk('GET /api/warmup/status', hit(anon, 'GET', '/api/warmup/status'))
        chk('GET /paper/<rid>', hit(anon, 'GET', '/paper/%s' % rid))
        chk('GET /download/<rid>', hit(anon, 'GET', '/download/%s' % rid))
        chk('GET /media/<rid>/x.png', hit(anon, 'GET', '/media/%s/x.png' % rid))
        chk('GET /q/<qid>', hit(anon, 'GET', '/q/%s' % qid))
        chk('POST /register 缺参', hit(anon, 'POST', '/register', data={}))
        chk('POST /exam/start/challenge 未登录', hit(anon, 'POST', '/exam/start/challenge', data={}))
        chk('POST /exam/start/retry 未登录', hit(anon, 'POST', '/exam/start/retry', data={}))

        print('\n2) 老师')
        chk('GET /api/warmup/status', hit(ts, 'GET', '/api/warmup/status'))
        chk('GET /paper/<rid>', hit(ts, 'GET', '/paper/%s' % rid))
        chk('GET /paper/<rid>/answers', hit(ts, 'GET', '/paper/%s/answers' % rid))
        chk('POST /paper/<rid>/answers 空', hit(ts, 'POST', '/paper/%s/answers' % rid, data={}))
        chk('GET /question/<qid>/edit', hit(ts, 'GET', '/question/%s/edit' % qid))
        chk('POST /question/<qid>/edit 空', hit(ts, 'POST', '/question/%s/edit' % qid, data={}))
        chk('POST /calc/parse 空', hit(ts, 'POST', '/calc/parse', data={}))
        chk('POST /paper/<rid>/parse', hit(ts, 'POST', '/paper/%s/parse' % rid, data={}))
        chk('POST /export/paper/<rid>', hit(ts, 'POST', '/export/paper/%s' % rid, data={}))
        chk('POST /export/exam/<eid>', hit(ts, 'POST', '/export/exam/%s' % eid, data={}))

        print('\n3) 学员')
        chk('POST /exam/start/challenge 空', hit(ss, 'POST', '/exam/start/challenge', data={}))
        chk('POST /exam/start/retry 空', hit(ss, 'POST', '/exam/start/retry', data={}))
        chk('GET /result/<eid>', hit(ss, 'GET', '/result/%s' % eid))
        chk('POST /result/<eid>/review', hit(ss, 'POST', '/result/%s/review' % eid, data={}))
        chk('POST /api/exam/<eid>/save 空', hit(ss, 'POST', '/api/exam/%s/save' % eid, data={}))

        print('\n未登录访问老师专属页')
        chk('GET /paper/<rid> 匿名', hit(anon, 'GET', '/paper/%s' % rid))
        chk('POST /export/paper 匿名', hit(anon, 'POST', '/export/paper/%s' % rid, data={}))
        chk('POST /paper/parse 匿名', hit(anon, 'POST', '/paper/%s/parse' % rid, data={}))
    finally:
        try:
            c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
            c.execute('DELETE FROM exams WHERE user_id NOT IN (SELECT id FROM users)')
            c.commit()
            print('\n清理完成')
        except Exception as e:
            print('清理异常', e)
        c.close()
    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
