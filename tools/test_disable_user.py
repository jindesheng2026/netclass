# -*- coding: utf-8 -*-
"""验证：停用账号（不能登录 + 已登录被踢出 + 可恢复）

临时建账号，测完删。用法：python tools/test_disable_user.py
"""
import os
import sqlite3
import sys

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')

ok = fail = 0
T, S = 'distest_t', 'distest_s'
PW = 'test123456'


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    ids = {}
    try:
        for un, role in ((T, 'teacher'), (S, 'student')):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                      ' VALUES(?,?,?,?,?,?,?,1,0)',
                      (un, generate_password_hash(PW), '停用测试' + role, role, '八年级', '数学',
                       '2026-12-03 23:00:00'))
            ids[role] = c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']
        c.commit()

        print('== 1. 正常状态')
        ss = requests.Session()
        r = ss.post(BASE + '/login', data={'username': S, 'password': PW},
                    headers={'CF-Connecting-IP': '203.0.113.31'}, allow_redirects=False, timeout=20)
        chk('学员登录 302', r.status_code == 302)
        chk('学习台 200', ss.get(BASE + '/home', timeout=20).status_code == 200)

        st = requests.Session()
        r = st.post(BASE + '/login', data={'username': T, 'password': PW},
                    headers={'CF-Connecting-IP': '203.0.113.32'}, allow_redirects=False, timeout=20)
        chk('老师登录 302', r.status_code == 302)
        r = st.get(BASE + '/teacher', timeout=30)
        chk('老师页有停用按钮', '停用' in r.text)
        chk('老师页显示正常状态', '正常' in r.text)

        print('== 2. 停用学员')
        r = st.post(BASE + '/teacher/student/%d/disable' % ids['student'],
                    allow_redirects=False, timeout=20)
        chk('停用接口 302', r.status_code == 302)
        row = c.execute('SELECT disabled, disabled_at FROM users WHERE id=?',
                        (ids['student'],)).fetchone()
        chk('库内 disabled=1', row['disabled'] == 1)
        chk('记录停用时间', bool(row['disabled_at']), row['disabled_at'] or '')

        print('== 3. 已登录会话被踢')
        r = ss.get(BASE + '/home', allow_redirects=False, timeout=20)
        chk('旧会话被重定向', r.status_code == 302, str(r.status_code))
        chk('重定向到登录页', '/login' in (r.headers.get('Location') or ''))
        r = ss.get(BASE + '/mistakes', allow_redirects=False, timeout=20)
        chk('错题本也拦住', r.status_code == 302)

        print('== 4. 不能重新登录')
        s2 = requests.Session()
        r = s2.post(BASE + '/login', data={'username': S, 'password': PW},
                    headers={'CF-Connecting-IP': '203.0.113.31'}, timeout=20)
        chk('登录页 200（留在原地）', r.status_code == 200)
        chk('提示已停用', '已被老师停用' in r.text)
        r = s2.get(BASE + '/home', allow_redirects=False, timeout=20)
        chk('没有拿到登录态', r.status_code == 302)

        print('== 5. 老师页状态')
        r = st.get(BASE + '/teacher', timeout=30)
        chk('显示已停用', '已停用' in r.text)
        chk('出现恢复按钮', '恢复' in r.text)
        r = st.post(BASE + '/teacher/student/%d/disable' % ids['student'],
                    allow_redirects=False, timeout=20)
        chk('重复停用不报错', r.status_code == 302)

        print('== 6. 恢复')
        r = st.post(BASE + '/teacher/student/%d/enable' % ids['student'],
                    allow_redirects=False, timeout=20)
        chk('恢复接口 302', r.status_code == 302)
        row = c.execute('SELECT disabled, disabled_at FROM users WHERE id=?',
                        (ids['student'],)).fetchone()
        chk('库内 disabled=0', row['disabled'] == 0)
        chk('清空停用时间', row['disabled_at'] is None)
        s3 = requests.Session()
        r = s3.post(BASE + '/login', data={'username': S, 'password': PW},
                    headers={'CF-Connecting-IP': '203.0.113.31'}, allow_redirects=False, timeout=20)
        chk('恢复后能登录', r.status_code == 302)
        chk('恢复后可看学习台', s3.get(BASE + '/home', timeout=20).status_code == 200)

        print('== 7. 权限与边界')
        r = s3.post(BASE + '/teacher/student/%d/disable' % ids['student'],
                    allow_redirects=False, timeout=20)
        chk('学员调停用接口 403', r.status_code == 403, str(r.status_code))
        r = st.post(BASE + '/teacher/student/%d/disable' % ids['teacher'],
                    allow_redirects=False, timeout=20)
        chk('老师账号不会被停用', c.execute('SELECT disabled FROM users WHERE id=?',
                                          (ids['teacher'],)).fetchone()['disabled'] == 0)
        r = st.post(BASE + '/teacher/student/9999999/disable', allow_redirects=False, timeout=20)
        chk('停用不存在的账号不报 500', r.status_code == 302)

        print('== 8. 停用不影响历史数据')
        r = st.get(BASE + '/history?uid=%d' % ids['student'], timeout=20)
        chk('老师仍能看该学员成绩单', r.status_code == 200, str(r.status_code))
    finally:
        c.execute('DELETE FROM login_events WHERE user_id IN (?,?)',
                  (ids.get('teacher', 0), ids.get('student', 0)))
        c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
        c.commit()
        c.close()
        print('\n清理测试账号完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())

