# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import qa, db
def q(st): return {'id':1,'resource_id':1,'seq':1,'qtype':'choice','stem':st,'options':'["A","B","C","D"]','answer':'B','analysis':'','_grade':''}
for lab,st,exp in [
 ('正常选择题','已知抛物线过（﹣2，0），则对称轴（　）\nA．x＝﹣1　B．y 轴　C．x＝2　D．x＝1',None),
 ('解析收尾混题干','如图，AB=8，则△PMN 周长的最小值为（　）\n故选：B．',True),
 ('只剩解析尾巴','即旋转中心为 M 点．\n故选：A．',True),
 ('答题空位','你认为哪个更好？答： ．',None),
 ('无标记','求 x 的值．',None),
]:
    r=qa.c_ans_leak(q(st),{})
    print('%-18s -> %s [%s]'%(lab,(r[:40] if r else 'None'),'OK' if ((r is None)==(exp is None)) else '!!'))
print()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,qtype from questions where pickable=1").fetchall()
    hit=[]
    for qid,rid,seq,st,qt in rows:
        qq={'id':qid,'resource_id':rid,'seq':seq,'qtype':qt,'stem':st or '','options':'[]','answer':'','analysis':'','_grade':''}
        r=qa.c_ans_leak(qq,{})
        if r: hit.append((qid,rid,seq,qt,r))
    print('池内 %d 题，Q20 命中 %d 题（卷 %d）'%(len(rows),len(hit),len(set(x[1] for x in hit))))
