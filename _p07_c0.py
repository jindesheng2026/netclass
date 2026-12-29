# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv, collections
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row

data={}
with open(r"data/export/_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): data[int(x['id'])]=x
ids=list(data); ph=",".join("?"*len(ids))
lib={r['id']:r for r in c.execute(f"SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer,is_final,pickable FROM questions WHERE id IN ({ph})",ids)}

def ans_state(a):
    a=(a or "").strip()
    if not a: return "空"
    if a in ("见试题解答内容","见解析","略","见答案"): return "占位符"
    if "【IMG:" in a: return "答案图"
    return "有效"

priv=re.compile(r"[\ue000-\uf8ff]")
wps=re.compile(r"[ìíî]")
frag=re.compile(r"不等式|方程组|x\s*≤|E．|F．|OA|①|②|③|④|选填|解答题|计算[:：]|解方程|化简|求证|求.*?值")
def option_clean(o):
    s=str(o)
    if priv.search(s): return "cmap私用区"
    if wps.search(s): return "大括号乱码"
    if frag.search(s): return "下题残文"
    if len(s)>40: return "选项超长"
    if len(re.findall(r"[xyab]\b",s))>=3: return "碎片堆叠"
    return ""

for bucket in ("clean_candidate","manual","rebuild"):
    sub=[x for x in data.values() if x['bucket']==bucket]
    agg=collections.Counter()
    notclean=collections.Counter()
    for x in sub:
        L=lib.get(int(x['id']))
        if L is None: agg["库内缺失"]+=1; continue
        st=ans_state(L['answer']); agg[st]+=1
        ana="有解析" if (L['analysis'] and L['analysis'].strip()) else "无解析"
        agg[ana]+=1
        if st=="有效" and L['analysis'] and L['analysis'].strip(): agg["答案+解析齐全"]+=1
        opts=json.loads(L['options'] or "[]")
        if len(opts)!=4: notclean[f"选项数={len(opts)}"]+=1
        for o in opts:
            d=option_clean(o)
            if d: notclean[d]+=1
    print(f"\n== {bucket} n={len(sub)}")
    print("  答案/解析:",dict(agg))
    print("  复核仍命中:",dict(notclean))

c.close()
