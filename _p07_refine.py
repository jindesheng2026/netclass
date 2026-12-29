# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv, collections
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row

data={}
with open(r"data/export/_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): data[int(x['id'])]=x
ids=list(data); ph=",".join("?"*len(ids))
lib={r['id']:r for r in c.execute(f"SELECT id,resource_id,seq,stem,options,answer,analysis,has_answer,is_final FROM questions WHERE id IN ({ph})",ids)}

def ans_state(a):
    a=(a or "").strip()
    if not a: return "空"
    if a in ("见试题解答内容","见解析","略","见答案"): return "占位符"
    if "【IMG:" in a: return "答案图"
    return "有效"

priv=re.compile(r"[\ue000-\uf8ff]")
wps=re.compile(r"[ìíî]")
cmap=re.compile(r"[æçèøö÷ðßþ]")
twoeq=re.compile(r"=\s*\S+.*=")
trail=re.compile(r"[\s，,、]\s*[0-9a-zA-Z]\s*$")

def classify(o):
    hard=[]; soft=[]
    for s in [str(x) for x in o]:
        if priv.search(s): hard.append("cmap私用区")
        if wps.search(s): hard.append("大括号乱码")
        if cmap.search(s): hard.append("cmap符号乱码")
        if twoeq.search(s): hard.append("选项挤两方程")
        if len(s)>40: hard.append("选项超长")
        if trail.search(s): soft.append("尾随残片")
    return sorted(set(hard)), sorted(set(soft))

buckets={"A_优先核对":[],"B_补答案解析":[],"C_回源重建":[]}
for qid,x in data.items():
    L=lib.get(qid)
    if L is None:
        buckets["C_回源重建"].append((qid,data[qid]['bucket'],"库内缺失","",L and L['answer'] or "")); continue
    opts=json.loads(L['options'] or "[]")
    hard,soft=classify(opts)
    st=ans_state(L['answer']); ana=bool(L['analysis'] and L['analysis'].strip())
    stem=(L['stem'] or "").strip()
    tags=hard+soft
    if len(opts)!=4: tags.append(f"选项数={len(opts)}")
    if len(stem)<15: tags.append("题干过短")
    if st!="有效": tags.append(f"答案{st}")
    if not ana: tags.append("无解析")
    if hard or len(opts)!=4 or len(stem)<15:
        b="C_回源重建"
    elif st!="有效" or not ana:
        b="B_补答案解析"
    else:
        b="A_优先核对"
    buckets[b].append((qid,data[qid]['bucket'],";".join(tags),";".join(soft),L['answer']))

for b,v in buckets.items():
    print(b,len(v))
    orig=collections.Counter(x[1] for x in v)
    print("   原桶:",dict(orig))

out=r"data\export\_p07_回源台账_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["档位","id","rid","seq","原桶","问题标签","符号散落提示","answer"])
    for b,v in buckets.items():
        for qid,ob,tags,soft,ans in v:
            L=lib[qid]
            w.writerow([b,qid,L['resource_id'],L['seq'],ob,tags,soft,ans])
print("\n台账 ->",out)
c.close()
