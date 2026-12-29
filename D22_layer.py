# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
EX={1203066,1202862,1048129,143400,807060}
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
a={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
rows=db.execute("""SELECT id,resource_id,qtype,stem,answer,analysis,has_answer FROM questions WHERE txt_reason LIKE '%答案字段是解析%' ORDER BY id""").fetchall()
IMG=re.compile(r'【IMG:[^】]+】')
def form(a):
    a=(a or '').strip()
    if not a: return 'EMPTY_空'
    rest=IMG.sub('',a).strip()
    if rest=='': return 'IMGONLY_答案图'
    if re.match(r'^(解[:：]|分析[:：]|解答[:：]|【解答】|【分析】|【详解】|【解析】|答[:：])',a): return 'PARSE_解析/过程串入'
    if re.match(r'^【第\d+空】',a): return 'BLANK_第N空错配'
    if re.match(r'^[A-DＡ-Ｄ√×对错是否错对0-9０-９\s\.\,\:：/\-x×÷%()（）≤≥<>≈°]+$',a): return 'VALUE_纯值但错配/空壳'
    return 'OTHER_题干复述/点评/笑话串入'
cat=collections.Counter(); out=[]
for r in rows:
    qid=r[0]
    if qid in EX or qid in g or qid in a or qid in m:
        c='GUARD_护栏跳过'
    else:
        c=form(r[5])
    cat[c]+=1
    out.append(dict(qid=qid,rid=r[1],qtype=r[2],ha=r[6],cat=c,ans=(r[5] or '')[:90].replace('\n','|'),stem=(r[3] or '')[:60].replace('\n','|')))
for k,v in sorted(cat.items()): print(v,k)
print("合计",len(out))
with open(r'E:\jin\netclass\scratch\D22\D22_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','qtype','ha','cat','ans','stem']); w.writeheader()
    for x in out: w.writerow(x)
db.close()
