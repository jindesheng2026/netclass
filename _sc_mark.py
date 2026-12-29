# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BK=re.compile(u'【知识点\\s*\\d|【题型\\s*\\d|【变式\\s*\\d')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,qtype,options,analysis,answer from questions where pickable=1").fetchall()
    o_bk=[]; o_img=[]; a_bk=[]; a_2anl=[]
    for q,rid,qt,op,an,ans in rows:
        op=op or ''; an=an or ''
        if BK.search(op): o_bk.append(q)
        elif u'【IMG:' in op: o_img.append(q)
        if BK.search(an): a_bk.append(q)
        if an.count(u'【分析】')>=2 or (an.count(u'【分析】')>=1 and an.count(u'【解答】')>=2): a_2anl.append(q)
    print('选项含板块标题:',len(o_bk),'| 选项含【IMG:',len(o_img))
    print('解析含板块标题:',len(a_bk),'| 解析【分析】重复:',len(a_2anl))
    print('交集 o_bk∩a_bk',len(set(o_bk)&set(a_bk)))
for name,ids in [('o_bk',o_bk),('a_bk',a_bk),('a_2anl',a_2anl)]:
    print(name,ids[:20])
