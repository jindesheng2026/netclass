# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
EX={1203066,1202862,1048129,143400,807060}
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
a={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE txt_reason LIKE '%B06%' ORDER BY id""").fetchall()
BR=re.compile(r'[íîìï]')
FRAC=re.compile(r'[æçèø]')
WATER=re.compile(r'微信|qq|QQ|93943383|页\s*共|知识点|考点|专题|菁优|学而思|版权|【答案|【解析|【变式')
HALF=re.compile(r'[<≤≥>]\s*$|=\s*$|\(\d+\)\s*$|^\s*$|³\s*$|£\s*$')
def classify(r):
    qid,stem,ans,ana=r[0],r[3] or '',r[5] or '',r[6] or ''
    if qid in EX or qid in g or qid in a or qid in m: return 'GUARD_护栏'
    blob=stem+'\n'+ans+'\n'+ana
    if FRAC.search(blob): return 'FRAC_分式坏码æçèø'
    if WATER.search(ans) or WATER.search(stem): return 'WATER_水印/标签串入'
    if HALF.search(ans.strip()): return 'HALF_答案半截'
    # 题干方程/不等式行数
    eqs=len(re.findall(r'[=<>≤≥]',stem))
    if eqs>=2 and BR.search(stem): return 'CLEAN_花括号待核'
    return 'OTHER_其他塌陷'
cat=collections.Counter(); out=[]
for r in rows:
    c=classify(r); cat[c]+=1
    out.append(dict(qid=r[0],rid=r[1],qtype=r[2],ha=r[7],cat=c,ans=(r[5] or '')[:80].replace('\n','|'),stem=(r[3] or '')[:70].replace('\n','|')))
for k,v in sorted(cat.items()): print(v,k)
print("合计",len(out))
import os
os.makedirs(r'E:\jin\netclass\scratch\D23',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D23\D23_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','qtype','ha','cat','ans','stem']); w.writeheader()
    for x in out: w.writerow(x)
db.close()
