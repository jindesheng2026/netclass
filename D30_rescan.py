# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
ann=re.compile(r'【\s*[\d\s]*\s*题?\s*答案')
cnt=collections.Counter(); pool=collections.Counter(); total=0; pt=0
for q in db.execute("SELECT id,options,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    try: opts=json.loads(q['options'] or '[]')
    except: continue
    if not any(ann.search(o) for o in opts): continue
    total+=1; pt+= q['pickable']==1
    for o in opts:
        if ann.search(o):
            has_img='【IMG:' in o
            if has_img: k='图选项残留'
            elif not re.sub(r'【IMG:[^】]*】','',o).strip(): k='剥后空'
            else: k='文本残留(ANNLEFT/OTHER)'
            cnt[k]+=1
            if q['pickable']==1: pool[k]+=1
print('族1 残留总题',total,'在池',pt)
for k in cnt: print(' ',k,'段',cnt[k],'在池',pool[k])
db.close()
