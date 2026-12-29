# -*- coding: utf-8 -*-
"""权限矩阵：谁能看谁的、谁能动谁的

临时建 1 老师 + 2 学员，测完删。用法：python tools/audit_perms.py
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

T, A, B = 'perm_t', 'perm_a', 'perm_b'
ok = fail = 0


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def login(un):
    s = requests.Session()
    r = s.post(BASE + '/login', data={'username': un, 'password': PW},
               headers={'CF-Connecting-IP': '198.51.100.%d' % (len(un) + ord(un[-1]) % 50)},
               allow_redirects=False, timeout=20)
    assert r.status_code == 302, (un, r.status_code)
    return s


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    ids = {}
    eid = hid = pid = rid = None
    try:
        for un, role in ((T, 'teacher'), (A, 'student'), (B, 'student')):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                      ' VALUES(?,?,?,?,?,?,?,1,0)',
                      (un, generate_password_hash(PW), '权限' + un, role,
                       '八年级' if role == 'student' else '八年级',
                       '数学' if role == 'student' else '', '2026-12-03 23:30:00'))
            ids[un] = c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']

        # B 的一场已交卷考试
        qs = [r['id'] for r in c.execute(
            "SELECT id FROM questions WHERE has_answer=1 AND qtype='choice' AND COALESCE(opts_bad,0)=0 LIMIT 3")]
        assert len(qs) == 3
        c.execute("INSERT INTO exams(user_id,kind,title,stage,grade,subject,question_ids,total_score,duration,"
                  "created_at,submitted_at,score,auto_score,status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,'done')",
                  (ids[B], 'paper', '权限测试卷', '初中', '八年级', '数学',
                   json.dumps(qs), 100, 30, '2026-12-03 22:00:00', '2026-12-03 22:20:00', 88, 88))
        eid = c.execute('SELECT MAX(id) FROM exams WHERE user_id=?', (ids[B],)).fetchone()[0]
        c.execute("INSERT INTO homework(student_id,title,grade,subject,qcount,status,created_at)"
                  " VALUES(?,?,?,?,?,'todo',?)",
                  (ids[B], '权限测试作业', '八年级', '数学', 5, '2026-12-03 22:00:00'))
        hid = c.execute('SELECT MAX(id) FROM homework WHERE student_id=?', (ids[B],)).fetchone()[0]
        c.execute("INSERT INTO plans(student_id,title,stage,grade,subject,created_at) VALUES(?,?,?,?,?,?)",
                  (ids[B], '权限测试计划', '初中', '八年级', '数学', '2026-12-03 22:00:00'))
        pid = c.execute('SELECT MAX(id) FROM plans WHERE student_id=?', (ids[B],)).fetchone()[0]
        r0 = c.execute("SELECT id FROM resources WHERE COALESCE(question_count,0)>=5 AND dup_of IS NULL LIMIT 1").fetchone()
        rid = r0['id'] if r0 else 1
        c.commit()

        sa = login(A)
        sb = login(B)
        st = login(T)

        print('== 1. 未登录一律拦回登录页')
        for p in ('/home', '/teacher', '/library', '/history', '/mistakes', '/homework', '/plans',
                  '/calc', '/topics', '/drill', '/challenge', '/result/%d' % eid):
            r = requests.get(BASE + p, allow_redirects=False, timeout=20)
            chk('未登录 %s' % p, r.status_code in (301, 302), str(r.status_code))

        print('== 2. 学员访问老师端')
        for p in ('/teacher', '/teacher/cond', '/teacher/gaps', '/teacher/cond.csv', '/teacher/gaps.csv'):
            r = sa.get(BASE + p, allow_redirects=False, timeout=30)
            chk('学员 %s 被拒' % p, r.status_code in (302, 403), str(r.status_code))
        for p in ('/teacher/student/%d/disable' % ids[B], '/teacher/student/%d/enable' % ids[B],
                  '/teacher/student/%d/reset_pwd' % ids[B], '/teacher/newip-seen',
                  '/teacher/warmup', '/teacher/reindex', '/teacher/fill-answers', '/backup/now'):
            r = sa.post(BASE + p, allow_redirects=False, timeout=30)
            chk('学员 POST %s 被拒' % p, r.status_code in (302, 403), str(r.status_code))
        row = c.execute('SELECT disabled FROM users WHERE id=?', (ids[B],)).fetchone()
        chk('学员没停用成别人', (row['disabled'] or 0) == 0)

        print('== 3. 跨学员数据')
        r = sa.get(BASE + '/result/%d' % eid, allow_redirects=False, timeout=30)
        chk('A 看 B 的成绩单 403', r.status_code == 403, str(r.status_code))
        r = sa.post(BASE + '/api/exam/%d/save' % eid, json={'answers': {str(qs[0]): 'A'}},
                    allow_redirects=False, timeout=20)
        chk('A 存 B 的答题 403', r.status_code == 403, str(r.status_code))
        r = sa.post(BASE + '/exam/%d/submit' % eid, json={'answers': {}}, allow_redirects=False, timeout=20)
        chk('A 交 B 的卷 403', r.status_code == 403, str(r.status_code))
        r = sa.get(BASE + '/exam/%d' % eid, allow_redirects=False, timeout=20)
        chk('A 打开 B 的卷 403', r.status_code == 403, str(r.status_code))
        r = sa.get(BASE + '/history?uid=%d' % ids[B], timeout=30)
        chk('A 用 uid 查 B 的学情看不到 B', '权限perm_b' not in r.text)
        r = sa.post(BASE + '/homework/%d/start' % hid, allow_redirects=False, timeout=20)
        chk('A 开 B 的作业 403', r.status_code == 403, str(r.status_code))
        r = sa.post(BASE + '/homework/%d/del' % hid, allow_redirects=False, timeout=20)
        chk('A 删 B 的作业 被拒', r.status_code in (302, 403), str(r.status_code))
        n = c.execute('SELECT COUNT(*) FROM homework WHERE id=?', (hid,)).fetchone()[0]
        chk('作业还在', n == 1)

        print('== 4. 本人正常可用')
        r = sb.get(BASE + '/result/%d' % eid, timeout=30)
        chk('B 看自己成绩 200', r.status_code == 200, str(r.status_code))
        r = sb.get(BASE + '/history', timeout=30)
        chk('B 看自己学情 200', r.status_code == 200)
        r = sb.get(BASE + '/homework', timeout=30)
        chk('B 看自己作业 200', r.status_code == 200)

        print('== 5. 老师正常可用，且只读不改学员卷')
        r = st.get(BASE + '/result/%d' % eid, timeout=30)
        chk('老师看成绩 200', r.status_code == 200)
        r = st.get(BASE + '/history?uid=%d' % ids[B], timeout=30)
        chk('老师按 uid 看学情 200', r.status_code == 200 and '权限perm_b' in r.text)
        c.execute("UPDATE exams SET status='ongoing' WHERE id=?", (eid,))
        c.commit()
        r = st.get(BASE + '/exam/%d' % eid, timeout=20)
        chk('老师看进行中的卷 200', r.status_code == 200)
        chk('老师页是只读模式', '老师查看模式' in r.text)
        chk('老师页没有交卷按钮', '交卷批改' not in r.text)
        r = st.post(BASE + '/exam/%d/submit' % eid, json={'answers': {}}, allow_redirects=False, timeout=20)
        chk('老师不能替交卷 403', r.status_code == 403, str(r.status_code))

        print('== 6. 账号安全')
        r = sa.post(BASE + '/account/reset/%d' % ids[B], data={'password': 'hacked123'},
                    allow_redirects=False, timeout=20)
        h = c.execute('SELECT password_hash FROM users WHERE id=?', (ids[B],)).fetchone()['password_hash']
        from werkzeug.security import check_password_hash
        chk('学员改不了别人密码', not check_password_hash(h, 'hacked123'))
        r = sa.post(BASE + '/account', data={'old_password': PW, 'new_password': 'test654321',
                                            'new_password2': 'test654321'}, allow_redirects=False, timeout=20)
        chk('本人能改密码', r.status_code == 302)
        r = sa.get(BASE + '/account', timeout=20)
        chk('改密成功页不回显明文', 'test654321' not in r.text)
        r = sa.post(BASE + '/account', data={'old_password': 'test654321', 'new_password': PW,
                                            'new_password2': PW}, allow_redirects=False, timeout=20)
        chk('密码改回', r.status_code == 302)

    finally:
        c.execute('DELETE FROM answers WHERE exam_id IN (SELECT id FROM exams WHERE user_id IN (?,?))',
                  (ids.get(A, 0), ids.get(B, 0)))
        c.execute('DELETE FROM exams WHERE user_id IN (?,?)', (ids.get(A, 0), ids.get(B, 0)))
        c.execute('DELETE FROM homework WHERE student_id IN (?,?)', (ids.get(A, 0), ids.get(B, 0)))
        c.execute('DELETE FROM plans WHERE student_id IN (?,?)', (ids.get(A, 0), ids.get(B, 0)))
        c.execute("DELETE FROM users WHERE username IN (?,?,?)", (T, A, B))
        c.commit()
        c.close()
        print('\n清理完成')
    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
