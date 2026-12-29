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
FRAC=re.compile(r'[æçèø]')
WATER=re.compile(r'微信|93943383|页\s*共|第\s*\d+\s*页|【知识点】|【考点】|专题\s*\d|菁优|学而思|版权')
def classify(r):
    qid,stem,ans,ana=r[0],r[3] or '',r[5] or '',r[6] or ''
    if qid in EX or qid in g or qid in a or qid in m: return 'GUARD_护栏'
    blob=stem+'\n'+ans+'\n'+ana
    if FRAC.search(blob): return 'FRAC_分式坏码æçèø'
    if WATER.search(blob): return 'WATER_页码/水印/标签'
    if re.search(r'\d\s*/\s*\d|½|⅓|⅔|¼|¾',blob): return 'FRACFLAT_分数拍平'
    if re.search(r'[<≤≥>]\s*$|=\s*[．。]?\s*$|\(\d+\)\s*[．。]?\s*$|=\s*$',ans.strip()): return 'HALF_答案半截'
    if re.search(r'[³£²⁰ð]',ans): return 'ENDCODE_端值乱码'
    eql=[l for l in stem.split('\n') if re.search(r'[=<>≤≥]',l)]
    if len(eql)<2: return 'EQMISS_式子缺失'
    return 'OTHER_方程组/三元/换元塌陷'
cat=collections.Counter(); out=[]
for r in rows:
    c=classify(r); cat[c]+=1
    out.append(dict(qid=r[0],rid=r[1],qtype=r[2],ha=r[7],cat=c,ans=(r[5] or '')[:80].replace('\n','|'),stem=(r[3] or '')[:70].replace('\n','|')))
for k,v in sorted(cat.items()): print(v,k)
print("合计",len(out))
guard=[(r[0],'g' if r[0] in g else 'a' if r[0] in a else 'm' if r[0] in m else 'EX') for r in rows if r[0] in EX or r[0] in g or r[0] in a or r[0] in m]
print("护栏",guard)
print("缺答案",[r[0] for r in rows if not r[7]])
print("total",db.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("txt_bad",db.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0])
print("pool",db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("golden",len(g),"answers去重",len(a),"manual",len(m))
os.makedirs(r'E:\jin\netclass\scratch\D23',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D23\D23_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','qtype','ha','cat','ans','stem']); w.writeheader()
    for x in out: w.writerow(x)
db.close()
