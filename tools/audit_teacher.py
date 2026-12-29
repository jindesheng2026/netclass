# -*- coding: utf-8 -*-
"""老师端运营链路：发码 / 导入 / 绑条码 / 导出 CSV / 重置密码 / 培训计划与收款

用法：python tools/audit_teacher.py [BASE]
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
TAG = 'tch' + str(int(time.time()))[-5:]
TCH, STU, PW = 't_' + TAG, 's_' + TAG, 'test1234'
BATCH = '巡检' + TAG[-4:]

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


def rnd12():
    return '%04d %04d %04d' % (random.randint(0, 9999), random.randint(0, 9999), random.randint(0, 9999))


def main():
    print('BASE=%s' % BASE)
    c = conn()
    c.execute("DELETE FROM users WHERE username IN (?,?)", (TCH, STU))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (TCH, generate_password_hash(PW), '链路老师', 'teacher', '', ''))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (STU, generate_password_hash(PW), '链路学员', 'student', '七年级', '数学'))
    c.commit()
    sid = c.execute('SELECT id FROM users WHERE username=?', (STU,)).fetchone()['id']
    c.close()

    t = requests.Session()
    t.post(BASE + '/login', data={'username': TCH, 'password': PW}, timeout=60)

    print('\n1) 批量发码（3 个，绑定七年级，每码 2 套）')
    r = t.post(BASE + '/teacher/codes', data={'n': 3, 'grade': '七年级', 'quota': 2, 'batch': BATCH},
               timeout=120, allow_redirects=True)
    chk('发码页 200', r.status_code == 200)
    c = conn()
    made = c.execute('SELECT * FROM redeem_codes WHERE batch=?', (BATCH,)).fetchall()
    c.close()
    chk('生成 3 个码', len(made) == 3, '实际 %d' % len(made))
    if made:
        chk('绑定年级与额度正确', made[0]['grade'] == '七年级' and made[0]['quota'] == 2)
        chk('码是 12 位分组格式', bool(re.match(r'^\d{4} \d{4} \d{4}$', made[0]['code'])), made[0]['code'])
    chk('流水文件已记录', os.path.exists(os.path.join(ROOT, 'data', '卡密流水.csv')))

    print('\n2) 导入拼多多已发放的卡券')
    imp = [rnd12() for _ in range(2)]
    txt = '\n'.join(imp)
    r = t.post(BASE + '/teacher/codes/import', data={'codes': txt, 'quota': 1, 'batch': BATCH + 'I'},
               timeout=120, allow_redirects=True)
    chk('导入请求 200', r.status_code == 200)
    c = conn()
    got = c.execute("SELECT COUNT(*) n FROM redeem_codes WHERE batch=?", (BATCH + 'I',)).fetchone()['n']
    c.close()
    chk('导入 2 个码', got == 2, '实际 %d' % got)
    r = t.post(BASE + '/teacher/codes/import', data={'codes': txt, 'quota': 1, 'batch': BATCH + 'I'},
               timeout=120, allow_redirects=True)
    chk('重复导入被跳过', '跳过重复' in r.text)

    print('\n3) 绑定订单条码')
    code0 = made[0]['code'] if made else imp[0]
    bar = '2026%09d' % random.randint(0, 999999999)
    r = t.post(BASE + '/teacher/codes/bind', data={'pairs': '%s %s' % (code0, bar)},
               timeout=120, allow_redirects=True)
    chk('绑定请求 200', r.status_code == 200 and '已绑定 1 个条码' in r.text, r.text[:0])
    c = conn()
    bc = c.execute('SELECT barcode FROM redeem_codes WHERE code=?', (code0,)).fetchone()
    c.close()
    chk('条码已写库', bc and bc['barcode'] == bar, (bc['barcode'] if bc else ''))

    print('\n4) 用条码当验证码输（买家只给订单号也能用）')
    s2 = requests.Session()
    r = s2.post(BASE + '/redeem', data={'code': bar}, timeout=90, allow_redirects=False)
    chk('条形码可进入组卷', r.status_code == 302, str(r.status_code))

    print('\n5) 导出卡密 CSV')
    r = t.get(BASE + '/teacher/codes.csv', timeout=120)
    chk('CSV 200', r.status_code == 200)
    chk('CSV 表头正确', '卡券码' in r.text and '绑定年级' in r.text)
    chk('CSV 含刚发的码', code0 in r.text)

    print('\n6) 重置学员密码')
    r = t.post('%s/teacher/student/%d/reset_pwd' % (BASE, sid), data={'pwd': 'newpass123'},
               timeout=60, allow_redirects=True)
    chk('重置提示成功', '已重置' in r.text)
    s = requests.Session()
    r = s.post(BASE + '/login', data={'username': STU, 'password': 'newpass123'},
               timeout=60, allow_redirects=True)
    chk('新密码可登录', '退出' in r.text and '链路学员' in r.text)

    print('\n7) 培训计划与收款')
    r = t.post(BASE + '/plan/new', data={'student_id': sid, 'title': '链路测试培训',
                                         'grade': '七年级', 'subject': '数学',
                                         'total_lessons': 10, 'price': 150,
                                         'start_date': '2026-12-03'}, timeout=120, allow_redirects=False)
    loc = r.headers.get('Location', '')
    chk('建计划跳详情', r.status_code == 302 and '/plan/' in loc, loc)
    pid = int(re.search(r'/plan/(\d+)', loc).group(1)) if '/plan/' in loc else None
    if pid:
        r = t.post('%s/plan/%d' % (BASE, pid), data={'action': 'lesson', 'date': '2026-12-03',
                                                     'hours': 2, 'note': '第1次课', 'pay_now': '1'},
                   timeout=60, allow_redirects=True)
        chk('登记上课 200', r.status_code == 200)
        c = conn()
        recs = c.execute('SELECT kind, amount FROM plan_records WHERE plan_id=?', (pid,)).fetchall()
        c.close()
        kinds = [x['kind'] for x in recs]
        chk('上课与收款都记账', 'lesson' in kinds and 'payment' in kinds, str(kinds))
        paid = sum(x['amount'] or 0 for x in recs if x['kind'] == 'payment')
        chk('收款金额=2×150', abs(paid - 300) < 0.01, '%.2f' % paid)
        r = t.get('%s/plan/%d' % (BASE, pid), timeout=60)
        chk('计划详情 200 且含金额', r.status_code == 200 and '300' in r.text)
        r = s.get(BASE + '/myplan', timeout=60)
        chk('学员能看到自己的课', r.status_code == 200 and '链路测试培训' in r.text)
        r = t.post('%s/plan/%d' % (BASE, pid), data={'action': 'refund', 'amount': 100,
                                                     'date': '2026-12-03'}, timeout=60, allow_redirects=True)
        chk('退费可登记', '已登记退费' in r.text)
        r = t.post('%s/plan/%d' % (BASE, pid), data={'action': 'close'}, timeout=60, allow_redirects=True)
        chk('结束计划', '计划已结束' in r.text)

    print('\n8) 老师看学员学情')
    r = t.get(BASE + '/teacher', timeout=120)
    chk('老师首页 200', r.status_code == 200)
    r = t.get(BASE + '/history', timeout=60)
    chk('成绩单页 200', r.status_code == 200)

    print('\n清理')
    c = conn()
    if pid:
        c.execute('DELETE FROM plan_records WHERE plan_id=?', (pid,))
        c.execute('DELETE FROM schedules WHERE plan_id=?', (pid,))
        c.execute('DELETE FROM plans WHERE id=?', (pid,))
    c.execute("DELETE FROM redeem_codes WHERE batch LIKE ?", (BATCH + '%',))
    c.execute("DELETE FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE batch LIKE ?)", (BATCH + '%',))
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE username IN (?,?)', (TCH, STU))]
    if ids:
        c.execute('DELETE FROM users WHERE id IN (%s)' % ','.join('?' * len(ids)), ids)
    c.commit()
    c.close()

    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for i in issues:
        print('  ·', i)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
