# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
def cl(s,n):
    s=(s or '').replace('\n','⏎')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute('select b.id,b.stem,b.analysis,q.stem from _page_bak3 b join questions q on q.id=b.id').fetchall()
    p=r'E:\jin\netclass\data\export\页字与尾部题型_剥离台账_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','题干_前','题干_后','解析_前','改题干'])
        for qid,st,an,nst in rows:
            w.writerow([qid,cl(st,120),cl(nst,120),cl(an,120),'是' if st!=nst else '否'])
    print('台账',len(rows),'->',p)
