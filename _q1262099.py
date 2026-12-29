# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.subject,r.grade,r.path,r.ext from questions q join resources r on r.id=q.resource_id where q.id=?",(1262099,)).fetchone()
    print('题',r[0],'卷',r[1],'seq',r[2],'qtype',r[3],'pickable',r[9])
    print('卷名:',r[10],'|',r[11],r[12],'|',r[14])
    print('PDF:',r[13])
    print('--- stem ---'); print(r[4])
    print('--- options ---'); print(r[5])
    print('--- answer ---'); print(r[6][:400] if r[6] else None)
    print('  answer 长度',len(r[6] or ''))
    print('--- analysis ---'); print((r[7] or '')[:300])
    print('  analysis 长度',len(r[7] or ''))
    print('--- images ---'); print(r[8])
    print()
    print('=== 全库同类：answer 含 答案/解析 标记 ===')
    n=0; ln=[]
    for qid,an,st in c.execute("select id,answer,stem from questions where pickable=1"):
        if not an: continue
        if re.search(u'【答案】|【解析】|【详解】|【分析】', an):
            n+=1; ln.append(len(an))
    print('命中',n,'题')
    if ln:
        ln.sort()
        print('长度中位',ln[len(ln)//2],'最长',ln[-1],'>=500 的',sum(1 for x in ln if x>=500))
