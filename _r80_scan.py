# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
img_re=re.compile(r"【IMG:([^】]+)】")
# 虚词/标点，剥离后数有效字符
stop=set("若已知则的下列为于是当且仅设求计算化简比较大小前后左右上下分别如图所示用含的式子填空____．。，,；;：:（）()．.…-－=+×÷/＞<≥≤%°′″")
def eff_len(s):
    return sum(1 for ch in s if ch not in stop and not ch.isspace())

cand=[]; n=0; missing_stem=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,q.analysis,q.images,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    n+=1
    stem=r['stem'] or ""
    imgs=img_re.findall(stem)
    if not imgs: continue
    body=img_re.sub("",stem)
    el=eff_len(body)
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    # 信号：正文极短（≤5 有效字符）且挂图 1 张，题干公式/情境丢失
    if el<=5 and len(imgs)==1 and r['has_answer']==1:
        # 取图文件大小
        fn=imgs[0]
        fp=os.path.join("data","media",str(r['rid']),fn)
        sz=os.path.getsize(fp) if os.path.exists(fp) else -1
        cand.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
          "学科":(r['subject'] or "").strip(),"在池":int(inpool),"图KB":round(sz/1024,1),
          "正文":body.strip()[:24],"挂图":fn,"答案":(r['answer'] or "")[:20],"卷名":(r['name'] or "")[:30]})
        if el==0: missing_stem+=1

print("扫描",n)
print("候选(正文≤5字+单图+有答案)",len(cand),"在池",sum(x['在池'] for x in cand),"正文全空",missing_stem)
print("学科",dict(collections.Counter(x['学科'] for x in cand)))
print("图KB 分布 >40KB:",sum(1 for x in cand if x['图KB']>40))
with open(r"data\export\题干残缺靠答案图撑候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(cand[0].keys())); w.writeheader(); w.writerows(cand)
c.close()
