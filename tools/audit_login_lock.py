# -*- coding: utf-8 -*-
"""登录失败限流：同一「账号 + IP」连续 10 次失败锁 15 分钟

临时建 2 个学员，测完删。用法：python tools/audit_login_lock.py
"""
import os
import sqlite3
import sys

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
PW = 'test123456'
UN = 'lock_s'
UN2 = 'lock_t'

IP_A, IP_B, IP_C = '203.0.113.11', '203.0.113.12', '203.0.113.13'

ok = fail = 0


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def post(ip, password=PW, username=UN):
    return requests.post(BASE + '/login', data={'username': username, 'password': password},
                         headers={'CF-Connecting-IP': ip}, allow_redirects=False, timeout=20)


def fails(ip, username=UN):
    c = sqlite3.connect(DB, timeout=30)
    try:
        return c.execute('SELECT COUNT(*) FROM login_fails WHERE ip=? AND username=?',
                         (ip, username.lower())).fetchone()[0]
    finally:
        c.close()


def set_ts(ip, minute_ago, username=UN):
    c = sqlite3.connect(DB, timeout=30)
    try:
        c.execute("UPDATE login_fails SET ts=strftime('%Y-%m-%d %H:%M:%S','now','localtime', ?)"
                  " WHERE ip=? AND username=?",
                  ('-%d minutes' % minute_ago, ip, username.lower()))
        c.commit()
    finally:
        c.close()


def main():
    c = sqlite3.connect(DB, timeout=30)
    try:
        for un in (UN, UN2):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                      ' VALUES(?,?,?,?,?,?,?,1,0)',
                      (un, generate_password_hash(PW), '限流测试', 'student', '八年级', '数学', '2026-12-04 00:40:00'))
        for ip in (IP_A, IP_B, IP_C):
            c.execute('DELETE FROM login_fails WHERE ip=?', (ip,))
        c.commit()
    finally:
        c.close()

    try:
        print('== 1. 同账号同 IP 9 次失败不锁')
        codes = [post(IP_A, 'wrong1').status_code for _ in range(9)]
        chk('9 次全 200', codes == [200] * 9, str(codes))
        chk('流水记 9 条', fails(IP_A) == 9, str(fails(IP_A)))

        print('== 2. 同 IP 换个账号照常登录（组合键生效）')
        chk('同 IP 另一账号正确密码 302', post(IP_A, username=UN2).status_code == 302)
        chk('原账号流水未被清（9 条）', fails(IP_A) == 9, str(fails(IP_A)))

        print('== 3. 第 10 次失败当场锁')
        r10 = post(IP_A, 'wrong1')
        chk('第 10 次 429', r10.status_code == 429, str(r10.status_code))
        chk('提示含临时锁定', '临时锁定' in r10.text)
        chk('流水 10 条', fails(IP_A) == 10, str(fails(IP_A)))

        print('== 4. 锁定期内正确密码也进不去，且不继续累加')
        r = post(IP_A)
        chk('正确密码 429', r.status_code == 429, str(r.status_code))
        chk('提示剩余分钟', '分钟后再试' in r.text)
        for _ in range(3):
            post(IP_A, 'wrong2')
        chk('锁定期间不记失败（仍 10）', fails(IP_A) == 10, str(fails(IP_A)))

        print('== 5. 同账号换 IP 不受影响')
        chk('IP_B 正确密码 302', post(IP_B).status_code == 302)
        chk('IP_A 仍锁定', post(IP_A).status_code == 429)

        print('== 6. 大小写视为同一账号（不能靠大写绕过）')
        c = sqlite3.connect(DB, timeout=30)
        try:
            c.execute('DELETE FROM login_fails WHERE ip=?', (IP_C,))
            c.commit()
        finally:
            c.close()
        for _ in range(9):
            post(IP_C, 'wrong1', username=UN.upper())
        chk('大写 9 次流水 9', fails(IP_C) == 9, str(fails(IP_C)))
        r = post(IP_C, 'wrong1', username=UN)
        chk('第 10 次（小写）429', r.status_code == 429, str(r.status_code))

        print('== 7. 满 15 分钟自动解锁')
        set_ts(IP_A, 16)
        chk('16 分钟前 → 解开', post(IP_A).status_code == 302)

        print('== 8. 窗口外旧失败不计数（9 条 20 分钟前 + 1 条现在）')
        c = sqlite3.connect(DB, timeout=30)
        try:
            c.execute('DELETE FROM login_fails WHERE ip=?', (IP_C,))
            for _ in range(9):
                c.execute("INSERT INTO login_fails(ip,username,ts) VALUES(?,?,strftime('%Y-%m-%d %H:%M:%S','now','localtime','-20 minutes'))",
                          (IP_C, UN))
            c.commit()
        finally:
            c.close()
        post(IP_C, 'wrong1')
        chk('不锁', post(IP_C).status_code == 302)

        print('== 9. 成功只清本账号本 IP 的流水')
        c = sqlite3.connect(DB, timeout=30)
        try:
            c.execute('DELETE FROM login_fails WHERE ip=?', (IP_A,))
            for _ in range(5):
                c.execute("INSERT INTO login_fails(ip,username,ts) VALUES(?,?,strftime('%Y-%m-%d %H:%M:%S','now','localtime'))",
                          (IP_A, UN))
                c.execute("INSERT INTO login_fails(ip,username,ts) VALUES(?,?,strftime('%Y-%m-%d %H:%M:%S','now','localtime'))",
                          (IP_A, UN2))
            c.commit()
        finally:
            c.close()
        chk('登录前两账号各 5 条', fails(IP_A) == 5 and fails(IP_A, UN2) == 5)
        chk('登录 302', post(IP_A).status_code == 302)
        chk('本账号清零', fails(IP_A) == 0, str(fails(IP_A)))
        chk('同 IP 另一账号保留 5 条', fails(IP_A, UN2) == 5, str(fails(IP_A, UN2)))

    finally:
        c = sqlite3.connect(DB, timeout=30)
        try:
            for un in (UN, UN2):
                c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute('DELETE FROM login_fails WHERE ip IN (?,?,?)', (IP_A, IP_B, IP_C))
            c.commit()
        finally:
            c.close()
        print('清理完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
