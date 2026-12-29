# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")

CJK = re.compile(r'[\u4e00-\u9fff]')
TOK = re.compile(r'^[0-9A-Za-z\.\-−+×÷=/()（）\[\]]+$')
NUM = re.compile(r'^[0-9\.\-−]+$')

def tok(s): return [t for t in s.split() if t]
def formula_row(s):
    s=(s or '').strip()
    if not s or 'IMG' in s or CJK.search(s): return False
    if '=' in s or '/' in s: return False
    ts=tok(s)
    return bool(ts) and all(TOK.match(t) for t in ts)

def blocks(txt):
    if not txt: return []
    lines=[x.strip() for x in txt.split('\n')]; out=[]
    for i in range(1,len(lines)-1):
        up,mid,dn=lines[i-1],lines[i],lines[i+1]
        if '=' not in mid or CJK.search(mid) or len(mid)>16: continue
        if not formula_row(up) or not formula_row(dn): continue
        if len(tok(up))!=len(tok(dn)) or not (1<=len(tok(up))<=4): continue
        out.append((up,mid,dn))
    return out

def bucket(up,dn):
    ts=tok(up)+tok(dn)
    if all(NUM.match(t) for t in ts): return "A_数字分数堆叠"
    if all(re.search(r'[A-Za-z]',t) or NUM.match(t) for t in ts): return "B_含变量分式"
    return "C_几何比例/符号噪音"

c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("SELECT q.id,q.resource_id,r.subject,q.qtype,q.stem,q.analysis FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1").fetchall()

out_csv=r"E:\jin\netclass\data\export\拍平分式三行_台账_20261216.csv"
n_by={}; n_q=0; blk=0
with open(out_csv,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["题id","卷id","学科","题型","字段","桶","上行","中行","下行"])
    for qid,rid,subj,qt,stem,ana in rows:
        for field,txt in (("stem",stem),("analysis",ana)):
            for up,mid,dn in blocks(txt):
                b=bucket(up,dn)
                n_by[b]=n_by.get(b,0)+1; blk+=1
                w.writerow([qid,rid,subj,qt,field,b,up,mid,dn])
        if blocks(stem) or blocks(ana): n_q+=1

print("台账题:",n_q," 块:",blk)
print("分桶:",n_by)
print("->",out_csv)
c.close()
