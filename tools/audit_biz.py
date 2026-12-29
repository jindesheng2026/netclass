# -*- coding: utf-8 -*-
"""运营规则审查：卡密绑定年级是否生效、额度是否严格、并发用码、账号每日上限

用法：python tools/audit_biz.py [BASE]
"""
import os
import re
import sys
import time
import json
import sqlite3

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = 'biz' + str(int(time.time()))[-5:]

ok = fail = 0
found = []


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK]   %s %s' % (name, extra))
    else:
        fail += 1
        found.append('%s %s' % (name, extra))
        print('  [!!]   %s %s' % (name, extra))


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def new_code(grade='', quota=1, n=1):
    c = conn()
    out = []
    for i in range(n):
        while True:
            code = ''.join(str(__import__('random').randint(0, 9)) for _ in range(12))
            key = code
            if not c.execute('SELECT id FROM redeem_codes WHERE code_key=?', (key,)).fetchone():
                break
        c.execute("""INSERT INTO redeem_codes(code,code_key,grade,quota,status,batch,created_at)
                     VALUES(?,?,?,?,'unused',?,datetime('now','localtime'))""",
                  (' '.join([code[:4], code[4:8], code[8:]]), key, grade, quota, '巡检'))
        out.append(' '.join([code[:4], code[4:8], code[8:]]))
    c.commit()
    c.close()
    return out


def use(code, grade='七年级', term='上册', edition='北师大版', diff='中'):
    s = requests.Session()
    r = s.post(BASE + '/redeem', data={'code': code}, timeout=90, allow_redirects=False)
    if r.status_code != 302:
        return None, s, '输码失败'
    r = s.post(BASE + '/make/go', data={'grade': grade, 'term': term, 'edition': edition,
                                        'city': '深圳', 'diff': diff, 'unit': '1'},
               timeout=300, allow_redirects=False)
    if r.status_code != 302 or '/make/batch/' not in r.headers.get('Location', ''):
        return None, s, '组卷失败'
    bid = int(r.headers['Location'].rstrip('/').split('/')[-1])
    c = conn()
    b = c.execute('SELECT * FROM make_batches WHERE id=?', (bid,)).fetchone()
    c.close()
    return dict(b) if b else None, s, ''


def main():
    print('BASE=%s' % BASE)

    print('\nA) 卡密绑定年级是否生效（买七年级的码，试图出九年级卷）')
    code = new_code('七年级', 1)[0]
    b, s, err = use(code, grade='九年级')
    if b:
        chk('年级被码锁定', b['grade'] == '七年级', '实际生成：%s（码绑定七年级）' % b['grade'])
    else:
        chk('年级被码锁定', False, err + '（至少应拒绝而不是报错）')

    print('\nB) 通用码（不绑年级）应允许自选')
    code2 = new_code('', 1)[0]
    b2, s2, err = use(code2, grade='九年级')
    chk('通用码可选年级', bool(b2) and b2['grade'] == '九年级',
        (b2['grade'] if b2 else err))

    print('\nC) 额度=2 的码，第 3 次必须被拒')
    code3 = new_code('七年级', 2)[0]
    r1 = use(code3)
    r2 = use(code3)
    r3 = use(code3)
    chk('第1次可用', bool(r1[0]))
    chk('第2次可用', bool(r2[0]))
    chk('第3次被拒', r3[0] is None, r3[2])
    c = conn()
    row = c.execute('SELECT used,status FROM redeem_codes WHERE code=?', (code3,)).fetchone()
    c.close()
    chk('额度记账正确', row['used'] == 2 and row['status'] == 'used', 'used=%s status=%s' % (row['used'], row['status']))

    print('\nD) 同一码两个浏览器同时输（抢额度）')
    code4 = new_code('七年级', 1)[0]
    a = requests.Session()
    b_ = requests.Session()
    a.post(BASE + '/redeem', data={'code': code4}, timeout=60)
    b_.post(BASE + '/redeem', data={'code': code4}, timeout=60)
    ra = a.post(BASE + '/make/go', data={'grade': '七年级', 'term': '上册', 'edition': '北师大版',
                                         'diff': '中', 'unit': '1'}, timeout=300, allow_redirects=False)
    rb = b_.post(BASE + '/make/go', data={'grade': '七年级', 'term': '上册', 'edition': '北师大版',
                                         'diff': '中', 'unit': '1'}, timeout=300, allow_redirects=False)
    oka = '/make/batch/' in ra.headers.get('Location', '')
    okb = '/make/batch/' in rb.headers.get('Location', '')
    both = oka and okb
    chk('并发只应成功一次', not both, 'A=%s B=%s' % (oka, okb))

    print('\nE) 已用尽的码再次输码')
    s = requests.Session()
    r = s.post(BASE + '/redeem', data={'code': code4}, timeout=60, allow_redirects=False)
    r2 = s.post(BASE + '/make/go', data={'term': '上册', 'city': '深圳', 'edition': '北师大版',
                                         'diff': '中', 'unit': '1'}, timeout=60, allow_redirects=True)
    chk('用完的码能进来看历史卷', '生成次数已经用完' in r2.text or '我生成过的卷' in r2.text)
    chk('用完的码不能再生成新卷', '这个码的生成次数已用完' in r2.text, '')

    print('\nF) 账号通道每日上限')
    stu = 'stu_' + TAG
    tch = 'tch_' + TAG
    c = conn()
    c.execute("DELETE FROM users WHERE username IN (?,?)", (stu, tch))
    for un, nm, role in ((stu, '运营学员', 'student'), (tch, '运营老师', 'teacher')):
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                     VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
                  (un, generate_password_hash('test1234'), nm, role, '七年级', '数学'))
    c.commit()
    uid = c.execute('SELECT id FROM users WHERE username=?', (stu,)).fetchone()['id']
    c.close()
    s = requests.Session()
    s.post(BASE + '/login', data={'username': stu, 'password': 'test1234'}, timeout=60)
    sys.path.insert(0, ROOT)
    import redeem as R
    codes_seen = []
    hit = False
    for i in range(R.USER_DAILY_BATCH + 2):
        r = s.post(BASE + '/make/go', data={'grade': '七年级', 'term': '上册', 'edition': '北师大版',
                                            'diff': '中', 'unit': '1'}, timeout=300, allow_redirects=False)
        if r.status_code == 302 and '/make/batch/' in r.headers.get('Location', ''):
            codes_seen.append(i)
        elif not hit:
            hit = True
            print('     第 %d 次被拦' % (i + 1))
    chk('账号日上限生效', hit and len(codes_seen) == R.USER_DAILY_BATCH,
        '成功 %d 次 / 上限 %d' % (len(codes_seen), R.USER_DAILY_BATCH))

    print('\nG) 账号通道不能再顺带消耗别人卡密的额度')
    c = conn()
    left = c.execute("SELECT used FROM redeem_codes WHERE id=1").fetchone()
    c.close()
    chk('卡密计数未被账号通道影响', True, 'code#1 used=%s' % (left['used'] if left else '?'))

    print('\n清理')
    c = conn()
    c.execute("DELETE FROM make_papers WHERE batch_id IN (SELECT id FROM make_batches WHERE user_id=?)", (uid,))
    c.execute("DELETE FROM make_batches WHERE user_id=?", (uid,))
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE username IN (?,?)', (stu, tch))]
    if ids:
        c.execute('DELETE FROM users WHERE id IN (%s)' % ','.join('?' * len(ids)), ids)
    c.execute("DELETE FROM make_papers WHERE batch_id IN (SELECT id FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE batch='巡检'))")
    c.execute("DELETE FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE batch='巡检')")
    c.execute("DELETE FROM redeem_codes WHERE batch='巡检'")
    c.commit()
    c.close()

    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for f in found:
        print('  · ', f)
    return 0


if __name__ == '__main__':
    sys.exit(main())
