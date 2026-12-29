# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
ann=re.compile(r'【\s*\d*\s*题?答案\s*[】A-Za-z]?\s*】?\s*[A-Za-z]?\s*$')
img=re.compile(r'【IMG:')

txt=[]; imgann=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    try: opts=json.loads(q['options'] or '[]')
    except: opts=[]
    hit=[(i,o) for i,o in enumerate(opts) if re.search(r'【\s*\d*\s*题?答案',o)]
    if not hit: continue
    for i,o in hit:
        if img.search(o): imgann.append((q['id'],q['resource_id'],q['pickable'],q['answer'],i,o))
        else: txt.append((q['id'],q['resource_id'],q['pickable'],q['answer'],i,o))

print('文本尾标注',len(txt),'在池',sum(1 for x in txt if x[2]==1),'题',len(set(x[0] for x in txt)))
for x in txt: print('  ',x[0],'rid',x[1],'pick',x[2],'ans',x[3],'opt',x[4],'=',x[5][:50])
print('\n图尾标注',len(imgann),'在池',sum(1 for x in imgann if x[2]==1))
db.close()
