# -*- coding: utf-8 -*-
"""买家侧全链路：输码 → 生成卷 → 看预览 → 下 Word → 下分卷 ZIP → 额度用尽

临时建码与账号，测完删。用法：python tools/audit_redeem_flow.py
"""
import io
import json
import os
import sqlite3
import sys
import zipfile

import requests

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
CODE = '9000 0000 0001'
KEY = '900000000001'
VOID = '9000 0000 0002'
VKEY = '900000000002'
ok = fail = 0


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
    cid = None
    try:
        c.execute('DELETE FROM make_papers WHERE batch_id IN (SELECT id FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE code_key IN (?,?)))', (KEY, VKEY))
        c.execute('DELETE FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE code_key IN (?,?))', (KEY, VKEY))
        c.execute('DELETE FROM redeem_codes WHERE code_key IN (?,?)', (KEY, VKEY))
        c.execute("INSERT INTO redeem_codes(code,barcode,grade,quota,used,status,batch,note,created_at,code_key)"
                  " VALUES(?,?,?,?,?,'unused','测试','',?,?)",
                  (CODE, '', '', 1, 0, '2026-12-04 00:10:00', KEY))
        cid = c.execute('SELECT id FROM redeem_codes WHERE code_key=?', (KEY,)).fetchone()['id']
        c.execute("INSERT INTO redeem_codes(code,barcode,grade,quota,used,status,batch,note,created_at,code_key)"
                  " VALUES(?,?,?,?,?,'void','测试','',?,?)",
                  (VOID, '', '', 1, 0, '2026-12-04 00:10:00', VKEY))
        c.commit()

        s = requests.Session()
        print('== 1. 输码')
        r = s.get(BASE + '/redeem', timeout=20)
        chk('输码页 200', r.status_code == 200)
        r = s.post(BASE + '/redeem', data={'code': '1111 1111 1111'}, timeout=20)
        chk('假码提示未找到', '未找到' in r.text or '不对' in r.text)
        r = s.post(BASE + '/redeem', data={'code': VOID}, timeout=20)
        chk('作废码被拦', '作废' in r.text)
        r = s.post(BASE + '/redeem', data={'code': '900000000001'}, allow_redirects=False, timeout=20)
        chk('正确码 302 到 /make', r.status_code == 302 and '/make' in (r.headers.get('Location') or ''),
            r.headers.get('Location') or '')
        r = s.get(BASE + '/make', timeout=60)
        chk('生成页 200', r.status_code == 200)
        chk('显示剩余 1 次', '1' in r.text)
        r = s.get(BASE + '/make/plan?grade=八年级&term=上册&edition=北师大版', timeout=30)
        chk('单元接口 JSON', r.status_code == 200 and isinstance(r.json(), list), '%d 个单元' % len(r.json()))

        print('== 2. 没勾卷型不扣额度')
        r = s.post(BASE + '/make/go', data={'grade': '八年级', 'term': '上册', 'diff': '中'},
                   allow_redirects=False, timeout=60)
        used = c.execute('SELECT used FROM redeem_codes WHERE id=?', (cid,)).fetchone()['used']
        chk('额度没扣', used == 0, 'used=%s' % used)

        print('== 3. 生成整套（单元+期中+期末）')
        r = s.post(BASE + '/make/go',
                   data={'grade': '八年级', 'term': '上册', 'diff': '中', 'unit': '1', 'mid': '1', 'final': '1'},
                   allow_redirects=False, timeout=290)
        chk('生成 302', r.status_code == 302, str(r.status_code))
        loc = r.headers.get('Location') or ''
        chk('跳批次页', '/make/batch/' in loc, loc)
        bid = int(loc.rstrip('/').split('/')[-1])
        used = c.execute('SELECT used, status FROM redeem_codes WHERE id=?', (cid,)).fetchone()
        chk('额度扣 1 次', used['used'] == 1, 'used=%s' % used['used'])
        chk('码变已用', used['status'] == 'used', used['status'])
        ps = c.execute('SELECT * FROM make_papers WHERE batch_id=? ORDER BY seq', (bid,)).fetchall()
        chk('生成多份卷', len(ps) >= 10, '%d 份' % len(ps))
        chk('每份都有题', all(p['nq'] and p['nq'] >= 3 for p in ps))
        r = s.get(BASE + loc, timeout=60)
        chk('批次页 200', r.status_code == 200)

        print('== 4. 预览与下载')
        pid = ps[0]['id']
        r = s.get(BASE + '/make/paper/%d' % pid, timeout=60)
        chk('单卷预览 200', r.status_code == 200)
        chk('预览不带答案', '<b>答案：</b>' not in r.text)
        r = s.get(BASE + '/make/paper/%d?ans=1' % pid, timeout=60)
        chk('预览带答案', '<b>答案：</b>' in r.text)
        r = s.get(BASE + '/make/paper/%d/docx' % pid, timeout=120)
        chk('单卷 Word', r.status_code == 200 and r.content[:2] == b'PK', '%d 字节' % len(r.content))
        r = s.get(BASE + '/make/paper/%d/docx?ans=1' % pid, timeout=120)
        chk('单卷 Word（答案版）', r.status_code == 200 and r.content[:2] == b'PK')
        r = s.get(BASE + '/make/batch/%d/zip?part=1' % bid, timeout=290)
        chk('分卷 ZIP 200', r.status_code == 200 and r.content[:2] == b'PK', '%d 字节' % len(r.content))
        if r.content[:2] == b'PK':
            z = zipfile.ZipFile(io.BytesIO(r.content))
            names = [n for n in z.namelist() if n.endswith('.docx')]
            chk('第 1 包 6 份', len(names) == 6, '%d 份: %s' % (len(names), names[0] if names else ''))
        r = s.get(BASE + '/make/batch/%d/zip?part=99' % bid, timeout=60)
        chk('越界分包 404', r.status_code == 404, str(r.status_code))

        print('== 5. 额度用尽')
        r = s.post(BASE + '/make/go',
                   data={'grade': '八年级', 'term': '上册', 'diff': '中', 'unit': '1'},
                   allow_redirects=False, timeout=60)
        chk('再生成被拒 302', r.status_code == 302)
        used = c.execute('SELECT used FROM redeem_codes WHERE id=?', (cid,)).fetchone()['used']
        chk('额度没被多扣', used == 1, 'used=%s' % used)
        n = c.execute('SELECT COUNT(*) FROM make_batches WHERE code_id=?', (cid,)).fetchone()[0]
        chk('没多生成批次', n == 1, '%d 批' % n)
        r = s.get(BASE + '/make', timeout=30)
        chk('仍能回到历史卷列表', r.status_code == 200)

        print('== 6. 别人的批次看不了')
        s2 = requests.Session()
        r = s2.get(BASE + '/make/batch/%d' % bid, allow_redirects=False, timeout=20)
        chk('无会话看批次 403', r.status_code == 403, str(r.status_code))
        r = s2.get(BASE + '/make/paper/%d' % pid, allow_redirects=False, timeout=20)
        chk('无会话看单卷 403', r.status_code == 403, str(r.status_code))
        r = s2.get(BASE + '/make/batch/%d/zip' % bid, allow_redirects=False, timeout=20)
        chk('无会话下载 ZIP 403', r.status_code == 403, str(r.status_code))
        r = s2.get(BASE + '/make/batch/99999999', allow_redirects=False, timeout=20)
        chk('不存在的批次 403', r.status_code == 403, str(r.status_code))

        print('== 7. 绑年级的码不能越级')
        c.execute("UPDATE redeem_codes SET grade=?, used=0, status='unused' WHERE id=?", ('七年级', cid))
        c.commit()
        s3 = requests.Session()
        s3.post(BASE + '/redeem', data={'code': CODE}, allow_redirects=False, timeout=20)
        r = s3.post(BASE + '/make/go',
                    data={'grade': '九年级', 'term': '上册', 'diff': '中', 'mid': '1'},
                    allow_redirects=False, timeout=290)
        b = c.execute('SELECT grade FROM make_batches WHERE code_id=? ORDER BY id DESC LIMIT 1', (cid,)).fetchone()
        chk('年级被锁在七年级', b['grade'] == '七年级', b['grade'])

    finally:
        c.execute('DELETE FROM make_papers WHERE batch_id IN (SELECT id FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE code_key IN (?,?)))', (KEY, VKEY))
        c.execute('DELETE FROM make_batches WHERE code_id IN (SELECT id FROM redeem_codes WHERE code_key IN (?,?))', (KEY, VKEY))
        c.execute('DELETE FROM redeem_codes WHERE code_key IN (?,?)', (KEY, VKEY))
        c.commit()
        c.close()
        print('\n清理完成')
    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
