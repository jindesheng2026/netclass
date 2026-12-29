# -*- coding: utf-8 -*-
import sqlite3, re
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['1838601','2172163','1838071','2170983']:
    d=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(q,)).fetchone()
    for fld,t in [('stem',d['stem']),('ana',d['analysis'])]:
        for m in re.finditer(r'微信|QQ|资料|资讯|加微|扫码|王老师|同步|升学|页',t or ''):
            print(f"#{q} {fld} @{m.start()}: ...{re.sub(r'\s+',' ',t[max(0,m.start()-15):m.start()+25])}")
con.close()
