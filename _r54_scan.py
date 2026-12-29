# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")

def toks(s):
    return sorted(re.findall(r'[−\-±≤≥<>]?[0-9A-Za-zπ√]+', s))

c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT q.id,q.resource_id,r.subject,q.qtype,q.stem,q.answer,q.analysis
 FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.has_answer=1 AND length(COALESCE(q.answer,''))>3""").fetchall()
print("可扫:",len(rows))

out=r"E:\jin\netclass\data\export\答案重复与残文_台账_20261216.csv"
n_dup=0; n_tail=0; rows_out=[]

# 下题残文特征：分段函数大括号残片，只看字段末尾孤立行（以 { 起头、短行、含 ≤/<）
def tail_brace(txt):
    if not txt: return None
    lines=[x.strip() for x in txt.strip().split("\n") if x.strip()]
    if not lines: return None
    last=lines[-1]
    if last.startswith("{") and len(last)<40 and ("≤" in last or "<" in last):
        return last
    return None

for qid,rid,subj,qt,stem,ans,ana in rows:
    stem=stem or ""; ans=ans or ""; ana=ana or ""
    bucket=None
    # 答案重复：按 / 切两段，段内有“或”，token 集合相同；排除中文长答案
    zh=len(re.findall(r'[\u4e00-\u9fff]',ans))
    if "/" in ans and "或" in ans and zh/len(ans)<0.3:
        parts=[x.strip() for x in ans.split("/") if x.strip()]
        if len(parts)==2 and "或" in parts[0] and toks(parts[0])==toks(parts[1]):
            bucket="A_答案两段重复"
    # 残文混入 stem / analysis 末尾孤立大括号行
    tail_txt=""
    for fld,txt in (("stem",stem),("analysis",ana)):
        if bucket: break
        tb=tail_brace(txt)
        if tb:
            bucket="B_末尾大括号残文"; tail_txt=fld+":"+tb; break
    if bucket:
        rows_out.append([qid,rid,subj,qt,bucket,tail_txt,stem[:55].replace("\n"," "),ans[:45].replace("\n"," ")])
        if bucket.startswith("A"): n_dup+=1
        else: n_tail+=1

with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","学科","题型","桶","字段","题干(截)","答案(截)"])
    w.writerows(rows_out)
print("A 答案重复:",n_dup,"  B 残文混入:",n_tail,"  合计:",len(rows_out))
print("->",out)
c.close()
