# -*- coding: utf-8 -*-
"""卡密额度并发核销：同一个码同时提交两次，会不会出两套卷、额度扣成负

用法：python tools/audit_redeem_race.py
"""
import json
import os
import sqlite3
import sys
import threading
import time

import requests

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')

ok = fail = 0
CODE = '9999 8888 7777'


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [!!] %s %s' % (name, extra))


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    cid = None
    try:
        c.execute('DELETE FROM redeem_codes WHERE code=?', (CODE,))
        c.execute("INSERT INTO redeem_codes(code,quota,used,status,grade,created_at) VALUES(?,1,0,'unused','七年级','2026-12-03 23:40:00')",
                  (CODE,))
        cid = c.execute('SELECT id FROM redeem_codes WHERE code=?', (CODE,)).fetchone()['id']
        c.commit()

        s = requests.Session()
        r = s.post(BASE + '/redeem', data={'code': CODE}, timeout=20, allow_redirects=False)
        chk('输码进入 302', r.status_code == 302, str(r.status_code))

        form = {'unit': '0', 'mid': '0', 'final': '1', 'grade': '七年级', 'term': '上册', 'diff': '中'}
        results = {}

        def fire(tag):
            ss = requests.Session()
            ss.cookies.update(s.cookies)
            t0 = time.time()
            try:
                rr = ss.post(BASE + '/make/go', data=form, timeout=300, allow_redirects=False)
                results[tag] = (rr.status_code, rr.headers.get('Location') or '', time.time() - t0)
            except Exception as e:
                results[tag] = ('ERR', str(e)[:80], time.time() - t0)

        print('== 两个并发请求同时核销（码只有 1 次额度）')
        ts = [threading.Thread(target=fire, args=('A',)), threading.Thread(target=fire, args=('B',))]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        for k, v in sorted(results.items()):
            print('   请求%s：状态 %s ｜ 跳转 %s ｜ %.1fs' % (k, v[0], v[1][:40], v[2]))

        row = c.execute('SELECT used, quota, status FROM redeem_codes WHERE id=?', (cid,)).fetchone()
        chk('额度只扣 1 次', row['used'] == 1, 'used=%s quota=%s' % (row['used'], row['quota']))
        chk('没有扣成负数/超额', row['used'] <= row['quota'])
        n_batch = c.execute('SELECT COUNT(*) c FROM make_batches WHERE code_id=?', (cid,)).fetchone()['c']
        chk('只生成了一套', n_batch == 1, '实际 %d 套' % n_batch)

        print('\n== 用完后再提交')
        s2 = requests.Session()
        s2.cookies.update(s.cookies)
        r = s2.post(BASE + '/make/go', data=form, timeout=120, allow_redirects=True)
        n_batch2 = c.execute('SELECT COUNT(*) c FROM make_batches WHERE code_id=?', (cid,)).fetchone()['c']
        chk('用完不能再生成', n_batch2 == n_batch, '仍为 %d 套' % n_batch2)
        chk('页面提示已用完', '已经用完' in r.text or '已用完' in r.text)
        row2 = c.execute('SELECT used FROM redeem_codes WHERE id=?', (cid,)).fetchone()
        chk('额度没被继续扣', row2['used'] == 1, 'used=%s' % row2['used'])

        print('\n== 组卷失败时额度要退回（用空年级制造失败）')
        c.execute("INSERT INTO redeem_codes(code,quota,used,status,created_at) VALUES(?,2,0,'unused','2026-12-03 23:40:00')", ('9999 8888 7776',))
        cid2 = c.execute("SELECT id FROM redeem_codes WHERE code='9999 8888 7776'").fetchone()['id']
        c.commit()
        s3 = requests.Session()
        s3.post(BASE + '/redeem', data={'code': '9999 8888 7776'}, timeout=20, allow_redirects=False)
        s3.post(BASE + '/make/go', data={'unit': '0', 'mid': '0', 'final': '0'}, timeout=60)
        row3 = c.execute('SELECT used FROM redeem_codes WHERE id=?', (cid2,)).fetchone()
        chk('没勾卷型时不扣额度', row3['used'] == 0, 'used=%s' % row3['used'])

        print('\n== 作废码')
        c.execute("UPDATE redeem_codes SET status='void' WHERE id=?", (cid,))
        c.commit()
        s4 = requests.Session()
        s4.cookies.update(s.cookies)
        r = s4.post(BASE + '/make/go', data=form, timeout=60, allow_redirects=True)
        chk('作废码不能生成', '作废' in r.text)
    finally:
        rows = c.execute('SELECT id FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes'
                         " WHERE code IN (?,?))", (CODE, '9999 8888 7776')).fetchall()
        for b in rows:
            c.execute('DELETE FROM make_papers WHERE batch_id=?', (b['id'],))
        c.execute('DELETE FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes'
                  ' WHERE code IN (?,?))', (CODE, '9999 8888 7776'))
        c.execute('DELETE FROM redeem_codes WHERE code IN (?,?)', (CODE, '9999 8888 7776'))
        c.commit()
        c.close()
        print('\n清理完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
