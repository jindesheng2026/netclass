# -*- coding: utf-8 -*-
"""验证：访问日志按天落盘 + 新 IP 首登提示

临时建两个测试账号，测完删掉。用法：python tools/test_access_log.py
"""
import os
import sqlite3
import sys

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
LOG = os.path.join(ROOT, 'data', 'logs', 'access.log')

ok = fail = 0
U1, U2 = 'logtest_t', 'logtest_s'
PW = 'test123456'


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def log_tail(n=40):
    if not os.path.exists(LOG):
        return []
    with open(LOG, encoding='utf-8', errors='replace') as f:
        return [x.rstrip('\n') for x in f.readlines()[-n:]]


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    ids = []
    try:
        for un, role in ((U1, 'teacher'), (U2, 'student')):
            c.execute("DELETE FROM users WHERE username=?", (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)"
                      " VALUES(?,?,?,?,?,?,?,1)",
                      (un, generate_password_hash(PW), '日志测试' + role, role, '九年级', '数学',
                       '2026-12-03 22:50:00'))
            ids.append(c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id'])
        c.execute('DELETE FROM login_events WHERE user_id IN (?,?)', tuple(ids))
        c.commit()

        print('\n== 1. 访问日志（按天文件）')
        before = len(log_tail(200))
        s = requests.Session()
        r = s.get(BASE + '/login', timeout=20)
        chk('GET /login 200', r.status_code == 200)
        r = s.post(BASE + '/login', data={'username': U1, 'password': 'wrong-pass'},
                   headers={'CF-Connecting-IP': '203.0.113.11'}, timeout=20)
        chk('错密码不出账号', '账号或密码不正确' in r.text)
        lines = log_tail(200)
        chk('日志条数增加', len(lines) > before, '%d → %d' % (before, len(lines)))
        hit = [x for x in lines if '/login' in x]
        chk('记录了登录请求', bool(hit), hit[-1] if hit else '')
        chk('日志含 CF 真实 IP', any('203.0.113.11' in x for x in hit))
        chk('日志含状态码列', bool(hit) and hit[-1].split('\t')[-2].isdigit())

        print('\n== 2. 新 IP 首次登录')
        s1 = requests.Session()
        r = s1.post(BASE + '/login', data={'username': U1, 'password': PW},
                    headers={'CF-Connecting-IP': '203.0.113.11', 'User-Agent': 'TestUA/1.0'},
                    timeout=20, allow_redirects=False)
        chk('登录成功 302', r.status_code == 302, str(r.status_code))
        n1 = c.execute('SELECT COUNT(*) c FROM login_events WHERE user_id=?', (ids[0],)).fetchone()['c']
        chk('首次登录落一条', n1 == 1, '共 %d 条' % n1)

        r = requests.post(BASE + '/login', data={'username': U1, 'password': PW},
                          headers={'CF-Connecting-IP': '203.0.113.11'}, timeout=20,
                          allow_redirects=False)
        n2 = c.execute('SELECT COUNT(*) c FROM login_events WHERE user_id=?', (ids[0],)).fetchone()['c']
        chk('同 IP 再登录不重复', n2 == 1, '共 %d 条' % n2)

        r = requests.post(BASE + '/login', data={'username': U2, 'password': PW},
                          headers={'CF-Connecting-IP': '198.51.100.7'}, timeout=20,
                          allow_redirects=False)
        n3 = c.execute('SELECT COUNT(*) c FROM login_events WHERE user_id=?', (ids[1],)).fetchone()['c']
        chk('学员新 IP 也记录', n3 == 1)
        row = c.execute('SELECT ip, seen, ua FROM login_events WHERE user_id=?', (ids[1],)).fetchone()
        chk('记录 IP 正确', row['ip'] == '198.51.100.7', row['ip'])
        chk('初始未读 seen=0', row['seen'] == 0)

        print('\n== 3. 老师看板提示')
        r = s1.get(BASE + '/teacher', timeout=30)
        chk('老师页 200', r.status_code == 200)
        chk('出现提示区', '新地址登录提示' in r.text)
        chk('显示学员 IP', '198.51.100.7' in r.text)
        chk('显示账号名', 'logtest_s' in r.text or '日志测试student' in r.text)

        r = s1.post(BASE + '/teacher/newip-seen', timeout=20, allow_redirects=False)
        chk('标记已读 302', r.status_code == 302)
        left = c.execute('SELECT COUNT(*) c FROM login_events WHERE seen=0 AND user_id IN (?,?)',
                         tuple(ids)).fetchone()['c']
        chk('已读后无未读', left == 0, '剩 %d' % left)
        r = s1.get(BASE + '/teacher', timeout=30)
        chk('提示区消失', '新地址登录提示' not in r.text)

        print('\n== 4. 学员越权')
        s2 = requests.Session()
        s2.post(BASE + '/login', data={'username': U2, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.7'}, timeout=20)
        r = s2.post(BASE + '/teacher/newip-seen', timeout=20, allow_redirects=False)
        chk('学员点不到老师接口（302/403）', r.status_code in (302, 403), str(r.status_code))

        print('\n== 5. 日志文件')
        chk('access.log 存在', os.path.exists(LOG))
        chk('日志按 tab 分 7 列', all(len(x.split('\t')) == 7 for x in log_tail(10) if x))
        print('  最近 3 条：')
        for x in log_tail(3):
            print('   ', x.replace('\t', ' | '))
    finally:
        c.execute('DELETE FROM login_events WHERE user_id IN (?,?)', tuple(ids) if ids else (0, 0))
        c.execute('DELETE FROM users WHERE username IN (?,?)', (U1, U2))
        c.commit()
        c.close()
        print('\n清理测试账号与记录完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
