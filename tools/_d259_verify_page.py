# -*- coding: utf-8 -*-
"""页面验收：53644 出池后 paper 页应显示「题干残缺」红标，池内题数应下降"""
import sys, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import app

c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r1 = c.get('/paper/53644')
html = r1.get_data(as_text=True)
print('GET /paper/53644 ->', r1.status_code, '含「题干残缺」:', '题干残缺' in html,
      '页面长度', len(html))

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
q = con.execute('SELECT COUNT(*) n, SUM(has_answer) ha, SUM(pickable) pk, SUM(txt_bad) tb '
                'FROM questions WHERE resource_id=53644').fetchone()
print('卷 53644: 题%d 有答案%d 池内%d txt_bad%d' % (q['n'], q['ha'], q['pk'], q['tb']))
r2 = c.get('/library?subject=数学')
print('GET /library ->', r2.status_code, '长度', len(r2.get_data(as_text=True)))
