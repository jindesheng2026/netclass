# -*- coding: utf-8 -*-
"""账号审核制端到端测试：注册学员 → 被拦 → 老师开通 → 直接组卷导 Word

用法：python tools/test_approve.py [BASE]
测试账号与批次会打标记，结尾自动清理。
"""
import os
import sys
import time
import sqlite3

import requests

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')
TAG = 't' + str(int(time.time()))[-6:]
STU = 'stu_' + TAG
TCH = 'tch_' + TAG
PW = 'test1234'

ok = fail = 0


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK]   %s %s' % (name, extra))
    else:
        fail += 1
        print('  [FAIL] %s %s' % (name, extra))


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def cleanup():
    c = db()
    uids = [r[0] for r in c.execute('SELECT id FROM users WHERE username IN (?,?)', (STU, TCH)).fetchall()]
    if uids:
        q = ','.join('?' * len(uids))
        c.execute('DELETE FROM make_papers WHERE batch_id IN (SELECT id FROM make_batches WHERE user_id IN (%s))' % q, uids)
        c.execute('DELETE FROM make_batches WHERE user_id IN (%s)' % q, uids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % q, uids)
    c.execute("DELETE FROM redeem_codes WHERE batch='测试'")
    c.commit()
    c.close()


def main():
    print('BASE =', BASE)
    cleanup()

    s = requests.Session()
    print('\n1) 注册学员')
    r = s.post(BASE + '/register', data={
        'name': '审核测试生', 'username': STU, 'password': PW,
        'grade': '七年级', 'role': 'student'}, allow_redirects=True, timeout=60)
    chk('注册', r.status_code == 200)
    c = db()
    row = c.execute('SELECT * FROM users WHERE username=?', (STU,)).fetchone()
    c.close()
    chk('入库 role=student', row is not None and row['role'] == 'student')
    chk('默认未开通 approved=0', row is not None and (row['approved'] or 0) == 0)
    chk('注册提示含“老师确认”', '老师确认' in r.text)

    print('\n2) 未开通学员访问组卷页应被拦')
    r = s.get(BASE + '/make', allow_redirects=True, timeout=60)
    chk('落到学习台', r.status_code == 200 and '/home' in r.url, r.url)
    chk('提示待确认', '还没有通过老师确认' in r.text)

    print('\n3) 老师登录并开通')
    c = db()
    from werkzeug.security import generate_password_hash
    c.execute("DELETE FROM users WHERE username=?", (TCH,))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (TCH, generate_password_hash(PW), '审核测试师', 'teacher', '', ''))
    c.commit()
    sid = c.execute('SELECT id FROM users WHERE username=?', (STU,)).fetchone()['id']
    c.close()

    t = requests.Session()
    r = t.post(BASE + '/login', data={'username': TCH, 'password': PW}, allow_redirects=True, timeout=60)
    chk('老师登录', r.status_code == 200 and '退出' in r.text)
    r = t.get(BASE + '/teacher/users', timeout=60)
    chk('审核页可打开', r.status_code == 200 and '账号审核' in r.text)
    chk('列表含测试学员', STU in r.text)
    r = t.post(BASE + '/teacher/users', data={'uid': sid, 'act': 'ok'}, allow_redirects=True, timeout=60)
    chk('点开通成功', '已开通这个账号' in r.text)
    c = db()
    ap = c.execute('SELECT approved FROM users WHERE id=?', (sid,)).fetchone()['approved']
    c.close()
    chk('库内 approved=1', ap == 1)

    print('\n4) 开通后学员直接组卷')
    r = s.get(BASE + '/make', allow_redirects=True, timeout=60)
    chk('组卷页可进', r.status_code == 200 and '整套试卷生成' in r.text)
    chk('显示已开通账号', '已开通账号' in r.text)

    r = s.post(BASE + '/make/go', data={
        'grade': '七年级', 'term': '上册', 'edition': '北师大版', 'city': '深圳',
        'diff': '中', 'unit': '1'}, allow_redirects=False, timeout=300)
    loc = r.headers.get('Location', '')
    chk('生成跳批次页', r.status_code == 302 and '/make/batch/' in loc, loc)
    bid = loc.rstrip('/').split('/')[-1] if '/make/batch/' in loc else None

    if bid:
        r = s.get('%s/make/batch/%s' % (BASE, bid), timeout=120)
        chk('批次页 200', r.status_code == 200)
        c = db()
        pid = c.execute('SELECT id FROM make_papers WHERE batch_id=? ORDER BY seq', (bid,)).fetchone()['id']
        c.close()
        r = s.get('%s/make/paper/%d/docx' % (BASE, pid), timeout=300)
        chk('导出 Word 200', r.status_code == 200)
        chk('是 docx 字节', r.content[:2] == b'PK', '%d bytes' % len(r.content))

    print('\n5) 收回权限后又被拦')
    r = t.post(BASE + '/teacher/users', data={'uid': sid, 'act': 'no'}, allow_redirects=True, timeout=60)
    chk('点收回成功', '已收回这个账号' in r.text)
    r = s.get(BASE + '/make', allow_redirects=True, timeout=60)
    chk('再次被拦', '还没有通过老师确认' in r.text)

    print('\n6) 卡密通道不受影响')
    c = db()
    code = '9999 %s %s' % (TAG[:4], '1234')
    c.execute("""INSERT INTO redeem_codes(code,code_key,grade,quota,status,batch,created_at)
                 VALUES(?,?,?,1,'unused','测试',datetime('now','localtime'))""",
              (code, ''.join(ch for ch in code.upper() if ch.isalnum()), '七年级'))
    c.commit()
    c.close()
    u = requests.Session()
    r = u.post(BASE + '/redeem', data={'code': code}, allow_redirects=True, timeout=60)
    chk('卡密仍可进组卷', r.status_code == 200 and '整套试卷生成' in r.text)
    chk('卡密页显示卡券码', '卡券码' in r.text)

    print('\n清理测试数据')
    c = db()
    c.execute("DELETE FROM redeem_codes WHERE batch='测试' AND code LIKE ?", ('9999 ' + TAG[:4] + '%',))
    c.commit()
    c.close()
    cleanup()

    print('\n结果：通过 %d，失败 %d' % (ok, fail))
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
