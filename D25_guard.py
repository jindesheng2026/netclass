# -*- coding: utf-8 -*-
import sqlite3, os, sys, hashlib, collections, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
EX={1203066,1202862,1048129,143400,807060}
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
a={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
rows=db.execute("""SELECT id,resource_id,stem,answer,analysis,has_answer,qtype FROM questions WHERE txt_reason=?""",('统一质检 S06：同卷长答案塌缩',)).fetchall()
hit=[(r[0],'g' if r[0] in g else 'a' if r[0] in a else 'm' if r[0] in m else 'EX') for r in rows if r[0] in g or r[0] in a or r[0] in m or r[0] in EX]
print("护栏命中",hit)
print("总数",len(rows),"ha=1",sum(1 for r in rows if r[5]),"ha=0",sum(1 for r in rows if not r[5]))
# 重复劣版：stem+answer 归一化 hash
def norm(s): return ''.join((s or '').split())
grp=collections.defaultdict(list)
for r in rows:
    h=hashlib.md5((norm(r[2])+'||'+norm(r[3])).encode()).hexdigest()
    grp[h].append(r[0])
dups={k:v for k,v in grp.items() if len(v)>1}
print("重复组",len(dups),"涉及题",sum(len(v) for v in dups.values()))
for k,v in list(dups.items())[:20]: print("  DUP",v)
db.close()
