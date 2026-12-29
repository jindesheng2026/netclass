# -*- coding: utf-8 -*-
"""验收：99 卷出池后页面与数据"""
import sys, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import app

c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for rid in (37580, 40040):
    r = c.get('/paper/%d' % rid)
    print('GET /paper/%d -> %s 含题干残缺 %s' % (rid, r.status_code,
          '题干残缺' in r.get_data(as_text=True)))

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('\n37580 前 6 条（看相邻重复）:')
for q in con.execute('SELECT seq, stem FROM questions WHERE resource_id=37580 ORDER BY seq LIMIT 6'):
    print(' ', q['seq'], repr((q['stem'] or '')[:64]))

print('\n全库: 池内 %d / 总 %d / txt_bad %d' % (
    con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0],
    con.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
    con.execute('SELECT COUNT(*) FROM questions WHERE txt_bad=1').fetchone()[0]))
print('align_bad 卷级 flag: %d' % con.execute(
    "SELECT COUNT(*) FROM quality_flags WHERE flag='align_bad' AND active=1").fetchone()[0])
r = c.get('/library?subject=数学')
print('GET /library ->', r.status_code)
