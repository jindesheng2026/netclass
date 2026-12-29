# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
pat=re.compile(r'[a-zA-Z]\^[a-zA-Z][²³¹⁰\d]?\s*[−−-]\d')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,sub,stem,options,answer,analysis,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    s=q['stem'] or ''
    if pat.search(s) and '^(' not in s:
        rows.append(q)
by=collections.defaultdict(list)
for q in rows: by[q['resource_id']].append(q)
print('在池候选',len(rows),'分布卷',len(by))
for rid,qs in sorted(by.items(),key=lambda kv:-len(kv[1])):
    print('rid',rid,'题数',len(qs))
    for q in qs[:3]:
        print('   #%d [%s] ans=%s | %s'%(q['id'],q['qtype'],q['answer'],(q['stem'] or '')[:90].replace(chr(10),' ')))
db.close()
