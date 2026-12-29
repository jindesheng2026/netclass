# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9220-\\u92FF][\\u4e00-\\u9fff]')   # 鈠-鋿 + 汉字
SING=re.compile(u'[\\u9220-\\u92FF]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,seq,stem,answer,analysis from questions where resource_id=734387").fetchall()
    print('本卷题',len(rows))
    cnt=collections.Counter(); qh=0
    for qid,seq,st,an,al in rows:
        blob=(st or '')+'|'+(an or '')+'|'+(al or '')
        ms=BAD.findall(blob)
        if ms: qh+=1; cnt.update(ms)
    print('本卷含乱码题',qh)
    print('合成字 Top:',cnt.most_common(30))
    print('总出现',sum(cnt.values()))
    print('---- 全库 ----')
    n=c.execute("select count(*) from questions where pickable=1 and (stem like '%鈭%' or analysis like '%鈭%' or answer like '%鈭%' or stem like '%鈻%' or analysis like '%鈻%')").fetchone()[0]
    print('池内含 鈭/鈻 题',n)
    nr=c.execute("select count(distinct resource_id) from questions where pickable=1 and (stem like '%鈭%' or analysis like '%鈭%' or answer like '%鈭%' or stem like '%鈻%' or analysis like '%鈻%')").fetchone()[0]
    print('涉及卷',nr)
