# -*- coding: utf-8 -*-
"""输入健壮性巡检：注入、XSS 转义、超长/畸形参数、方法误用、会话失效

用法：python tools/audit_input.py [BASE]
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
T = 'in_t_' + TAG
S = 'in_s_' + TAG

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
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def cleanup():
    c = conn()
    where = "username GLOB 'in_s_*' OR username GLOB 'in_t_*'"
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE ' + where)]
    if ids:
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
        ex = [x[0] for x in c.execute('SELECT id FROM exams WHERE user_id IN (%s)' % ph, ids)]
        for e in ex:
            c.execute('DELETE FROM answers WHERE exam_id=?', (e,))
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % ph, ids)
        c.commit()
    n = c.execute('SELECT COUNT(*) c FROM users WHERE ' + where).fetchone()['c']
    c.close()
    print('  清掉 %d 个测试账号，残留 %d' % (len(ids), n))


def main():
    c = conn()
    c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
    for un, nm, role in ((T, '注入老师', 'teacher'), (S, '注入学员', 'student')):
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                     VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
                  (un, generate_password_hash(PW), nm, role, '七年级', '数学'))
    n0 = c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    q0 = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    c.commit()
    c.close()

    s = requests.Session()
    s.post(BASE + '/login', data={'username': S, 'password': PW}, timeout=60)
    t = requests.Session()
    t.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)

    print('1) SQL 注入尝试')
    payloads = ["' OR '1'='1", "'; DROP TABLE users;--", "1' UNION SELECT 1,2,3--",
                "%' OR name LIKE '%"]
    for p in payloads:
        r = t.get(BASE + '/library', params={'q': p}, timeout=120)
        chk('检索参数 %r' % p[:18], r.status_code == 200, str(r.status_code))
    r = requests.post(BASE + '/login', data={'username': "' OR 1=1--", 'password': 'x'},
                      timeout=60, allow_redirects=False)
    chk('登录名注不进去', r.status_code in (200, 302), str(r.status_code))
    c = conn()
    n1 = c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    q1 = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    c.close()
    chk('注入后用户表没被破坏', n1 == n0, '%d -> %d' % (n0, n1))
    chk('注入后题目表没被破坏', q1 == q0, '%d -> %d' % (q0, q1))

    print('\n2) XSS 回显转义')
    xss = '<img src=x onerror=alert(1)>'
    r = t.get(BASE + '/library', params={'q': xss}, timeout=120)
    chk('检索回到 200', r.status_code == 200, str(r.status_code))
    chk('未原样输出脚本标签', xss not in r.text, '原样出现' if xss in r.text else '')
    chk('已转义成实体', '&lt;img' in r.text or '&lt;' in r.text)
    r = t.get(BASE + '/teacher/gaps', params={'grade': '<script>alert(1)</script>'}, timeout=120)
    chk('筛选参数注入脚本不崩', r.status_code == 200, str(r.status_code))
    chk('页面未原样输出 <script>', '<script>alert(1)</script>' not in r.text)

    print('\n3) 超长与畸形参数')
    long = 'A' * 5000
    r = t.get(BASE + '/library', params={'q': long}, timeout=180)
    chk('5000 字关键词不崩', r.status_code == 200, str(r.status_code))
    r = t.get(BASE + '/library', params={'page': 'abc'}, timeout=60)
    chk('页码非数字不崩', r.status_code in (200, 302, 400), str(r.status_code))
    r = t.get(BASE + '/library', params={'page': '-5'}, timeout=60)
    chk('负页码不崩', r.status_code in (200, 302), str(r.status_code))
    r = s.get(BASE + '/q/abc', timeout=60)
    chk('题号非数字 404', r.status_code == 404, str(r.status_code))
    r = s.get(BASE + '/paper/99999999', timeout=60)
    chk('不存在的卷 404', r.status_code == 404, str(r.status_code))
    r = s.get(BASE + '/exam/99999999', timeout=60)
    chk('不存在的考试 404', r.status_code == 404, str(r.status_code))
    r = t.post(BASE + '/login', data={'username': '\x00emoji😀', 'password': ''}, timeout=60,
               allow_redirects=False)
    chk('空密码 + 怪字符不崩', r.status_code in (200, 302), str(r.status_code))

    print('\n4) HTTP 方法误用')
    r = t.get(BASE + '/logout', timeout=60, allow_redirects=False)
    chk('GET /logout 可用（302）', r.status_code in (301, 302, 200), str(r.status_code))
    r = s.get(BASE + '/practice/build', timeout=60)
    chk('GET 组卷页 200', r.status_code == 200, str(r.status_code))
    r = s.request('DELETE', BASE + '/home', timeout=60)
    chk('DELETE /home 被拒 405', r.status_code == 405, str(r.status_code))
    r = s.request('PUT', BASE + '/practice/build', timeout=60)
    chk('PUT 组卷被拒 405', r.status_code == 405, str(r.status_code))

    print('\n5) 未登录访问受保护页面')
    anon = requests.Session()
    for path, name in (('/home', '学习台'), ('/library', '资料库'), ('/mistakes', '错题本'),
                       ('/history', '成绩单'), ('/practice/build', '组卷'),
                       ('/teacher', '老师端'), ('/account', '账号')):
        r = anon.get(BASE + path, timeout=60, allow_redirects=False)
        chk('未登录 %s 被挡' % name, r.status_code in (301, 302), str(r.status_code))
    r = anon.get(BASE + '/media/13/a.png', timeout=30, allow_redirects=False)
    chk('未登录取图被挡', r.status_code in (301, 302), str(r.status_code))

    print('\n6) 退出后会话失效')
    s2 = requests.Session()
    s2.post(BASE + '/login', data={'username': S, 'password': PW}, timeout=60)
    r = s2.get(BASE + '/home', timeout=60)
    chk('登录后能进学习台', r.status_code == 200, str(r.status_code))
    s2.get(BASE + '/logout', timeout=60)
    r = s2.get(BASE + '/home', timeout=60, allow_redirects=False)
    chk('退出后学习台被挡', r.status_code in (301, 302), str(r.status_code))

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
