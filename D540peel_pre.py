# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
LEAD=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】','【考点】','【点评】','【名师点睛】']
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
EX={1203066,1202862,1048129,143400,807060}
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
cand=[]; guard=0
for r in rows:
    stem=r['stem'] or ''
    if not any(t in stem for t in LEAD): continue
    ans=(r['answer'] or '').strip(); ana=(r['analysis'] or '').strip()
    if ana: continue  # C 档解析已在，另计
    nans=stem.count('【答案】')
    if nans!=1: continue  # 多题串揉另档
    pos=[(stem.find(t),t) for t in LEAD if stem.find(t)>=0]; pos.sort(); i,tag=pos[0]
    pre=stem[:i].strip()
    if len(pre)<6: continue
    seg=stem.split('【答案】',1)[1]
    seg=re.split(r'【分析】|【详解】|【思路点拨】|【解题过程】|【解答】|【解析】',seg)[0]
    ac=re.sub(r'[．。\s；;，,、]','',ans); sc=re.sub(r'[．。\s；;，,、]','',seg)
    if not (ac and ac in sc): continue  # answer 塌陷另档
    gd=r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX
    if gd: guard+=1; continue
    cand.append((r['id'],r['resource_id'],r['qtype'],pre,stem[i:]))
print('可剥离候选',len(cand),'护栏跳过',guard)
for c in cand[:12]:
    print('='*60)
    print(f"#{c[0]} rid{c[1]} [{c[2]}]")
    print('PRE :',repr(c[3][:120]))
    print('TAIL:',repr(c[4][:140]))
db.close()
