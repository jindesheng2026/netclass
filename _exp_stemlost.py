# -*- coding: utf-8 -*-
import sys, csv, re
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(s):
    if s is None: return ''
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute('select id,resource_id,seq,qtype,stem,answer,pickable from _stemlost_out_bak order by resource_id,seq').fetchall()
    with open(r'E:\jin\netclass\data\export\空题干_出池_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题号','卷id','卷内序','题型','题干(截)','答案(截)','处置'])
        for r in rows:
            w.writerow([r[0],r[1],r[2],r[3],clean((r[4] or '')[:60]),clean((r[5] or '')[:40]),'出池'])
    print('出池台账',len(rows))
    fix=[(1252414,'题干只剩配图标记，从PDF文本层重建题干+解析'),
         (1682691,'题干只剩电路图，从PDF第3页末第14题补全文'),
         (1812205,'题干只剩口罩照片，从PDF第2页第6题补全文'),
         (1295963,'题干只剩方程组图片，补「解方程组」')]
    with open(r'E:\jin\netclass\data\export\空题干_修复_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题号','处置','说明'])
        for x in fix: w.writerow(x)
    print('修复台账',len(fix))
