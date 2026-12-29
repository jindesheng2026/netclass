# -*- coding: utf-8 -*-
"""卡密售后与检索：重置 / 作废 / 恢复 / 搜索 / 分页

用法：python tools/audit_codes_op.py [BASE]
"""
import os
import re
import sys
import time
import random
import sqlite3

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
TCH, PW, BATCH = 'op_t_' + TAG, 'test1234', '售后' + TAG

ok = fail = 0
issues = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        issues.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def main():
    c = conn()
    c.execute("DELETE FROM users WHERE username=?", (TCH,))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (TCH, generate_password_hash(PW), '售后老师', 'teacher', '', ''))
    c.commit()
    c.close()

    t = requests.Session()
    t.post(BASE + '/login', data={'username': TCH, 'password': PW}, timeout=60)
    r = t.post(BASE + '/teacher/codes', data={'n': 1, 'grade': '七年级', 'quota': 2, 'batch': BATCH},
               timeout=120, allow_redirects=True)
    m = re.search(r'made=([\d%20]+)', r.url)
    c = conn()
    row = c.execute('SELECT * FROM redeem_codes WHERE batch=?', (BATCH,)).fetchone()
    c.close()
    chk('发码成功', bool(row), r.url)
    if not row:
        return 1
    code = row['code']
    print('  测试码 %s' % code)

    print('\n1) 用码组卷一次（quota=2）')
    s = requests.Session()
    s.post(BASE + '/redeem', data={'code': code}, timeout=90, allow_redirects=False)
    r = s.post(BASE + '/make/go', data={'term': '上册', 'city': '深圳', 'edition': '北师大版',
                                        'diff': '中', 'unit': '1'}, timeout=280, allow_redirects=False)
    loc = r.headers.get('Location', '')
    chk('首次组卷成功', '/make/batch/' in loc, loc)
    c = conn()
    r1 = c.execute('SELECT used,status FROM redeem_codes WHERE id=?', (row['id'],)).fetchone()
    c.close()
    chk('已用 1 次（还剩 1 次）', r1['used'] == 1, 'used=%s status=%s' % (r1['used'], r1['status']))

    print('\n2) 重置次数')
    r = t.post(BASE + '/teacher/codes/op', data={'code': code, 'action': 'reset'},
               timeout=60, allow_redirects=True)
    chk('重置提示', '已重置 1 个卡密' in r.text, r.text[:0])
    c = conn()
    r2 = c.execute('SELECT used,status,used_at FROM redeem_codes WHERE id=?', (row['id'],)).fetchone()
    c.close()
    chk('次数清零可再用', r2['used'] == 0 and r2['status'] == 'unused' and not r2['used_at'],
        'used=%s status=%s' % (r2['used'], r2['status']))

    print('\n3) 作废后输码被拦')
    t.post(BASE + '/teacher/codes/op', data={'code': code, 'action': 'void'}, timeout=60)
    s2 = requests.Session()
    r = s2.post(BASE + '/redeem', data={'code': code}, timeout=90, allow_redirects=True)
    chk('作废码输不进去', '已作废' in r.text, r.url)
    r = s2.post(BASE + '/make/go', data={'term': '上册', 'unit': '1', 'diff': '中'},
                timeout=120, allow_redirects=True)
    chk('作废码不能提交组卷', '请先输入卡密' in r.text or '已作废' in r.text)
    c = conn()
    r3 = c.execute('SELECT used FROM redeem_codes WHERE id=?', (row['id'],)).fetchone()
    c.close()
    chk('作废码不消耗额度', r3['used'] == 0, 'used=%s' % r3['used'])

    print('\n4) 恢复')
    t.post(BASE + '/teacher/codes/op', data={'code': code, 'action': 'restore'}, timeout=60)
    c = conn()
    r4 = c.execute('SELECT status FROM redeem_codes WHERE id=?', (row['id'],)).fetchone()
    c.close()
    chk('恢复为未用', r4['status'] == 'unused', r4['status'])
    s3 = requests.Session()
    s3.post(BASE + '/redeem', data={'code': code}, timeout=90, allow_redirects=False)
    r = s3.get(BASE + '/make', timeout=60)
    chk('恢复后可进组卷页', '本码还可生成' in r.text, r.url)

    print('\n5) 搜索与分页')
    pre = code.replace(' ', '')[:4]
    r = t.get(BASE + '/teacher/codes', params={'q': pre}, timeout=120)
    chk('按码前缀搜到', code in r.text, 'q=%s' % pre)
    r = t.get(BASE + '/teacher/codes', params={'q': BATCH}, timeout=120)
    chk('按批次搜到', code in r.text)
    r = t.get(BASE + '/teacher/codes', params={'q': 'zzzz不存在'}, timeout=120)
    chk('搜不到时不报错', r.status_code == 200 and '共 0 条' in r.text)
    r = t.get(BASE + '/teacher/codes', params={'p': 2}, timeout=120)
    chk('第 2 页可打开', r.status_code == 200 and '第 2/' in r.text or r.status_code == 200)

    print('\n6) 次数用完仍能找回之前生成的卷')
    t.post(BASE + '/teacher/codes/op', data={'code': code, 'action': 'reset'}, timeout=60)
    s4 = requests.Session()
    s4.post(BASE + '/redeem', data={'code': code}, timeout=90, allow_redirects=False)
    s4.post(BASE + '/make/go', data={'term': '上册', 'city': '深圳', 'edition': '北师大版',
                                     'diff': '中', 'unit': '1'}, timeout=280, allow_redirects=False)
    s4.post(BASE + '/make/go', data={'term': '上册', 'city': '深圳', 'edition': '北师大版',
                                     'diff': '中', 'unit': '1'}, timeout=280, allow_redirects=False)
    c = conn()
    r6 = c.execute('SELECT used,quota FROM redeem_codes WHERE id=?', (row['id'],)).fetchone()
    c.close()
    chk('两次用完', r6['used'] == r6['quota'], 'used=%s/%s' % (r6['used'], r6['quota']))
    s5 = requests.Session()
    r = s5.post(BASE + '/redeem', data={'code': code}, timeout=90, allow_redirects=True)
    chk('用完还能进来看历史卷', '生成次数已经用完' in r.text and '我生成过的卷' in r.text, r.url)

    print('\n7) 流水记录了售后动作')
    lf = os.path.join(ROOT, 'data', '卡密流水.csv')
    txt = open(lf, encoding='utf-8-sig').read() if os.path.exists(lf) else ''
    chk('流水含重置记录', '重置次数' in txt)
    chk('流水含作废记录', '作废' in txt)

    print('\n清理')
    c = conn()
    ids = [r['id'] for r in c.execute('SELECT id FROM redeem_codes WHERE batch=?', (BATCH,))]
    if ids:
        mk = ','.join('?' * len(ids))
        bids = [r['id'] for r in c.execute('SELECT id FROM make_batches WHERE code_id IN (%s)' % mk, ids)]
        for b in bids:
            c.execute('DELETE FROM make_papers WHERE batch_id=?', (b,))
        c.execute('DELETE FROM make_batches WHERE code_id IN (%s)' % mk, ids)
        c.execute('DELETE FROM redeem_codes WHERE id IN (%s)' % mk, ids)
    c.execute('DELETE FROM users WHERE username=?', (TCH,))
    c.commit()
    c.close()

    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for i in issues:
        print('  ·', i)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
