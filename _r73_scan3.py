# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
TAIL=set("，、；：,;:")
OPEN=set("？?。．_）)】」")
ARTS={"语文","英语","道法","历史"}
ESSAY_RE=re.compile(r"文中不得出现|不得出现真实|文章结构|条理清楚|词数|评分|作文|语句通顺|真情实感")
rows=[]
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
  WHERE q.stem IS NOT NULL"""):
    s=(r['stem'] or "").strip()
    if not s or r['qtype'] not in ("solve","fill"): continue
    if s[-1] not in TAIL or any(ch in OPEN for ch in s[-3:]): continue
    has_img="【IMG" in s
    subj=(r['subject'] or "").strip()
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    reasons=[]
    if has_img: reasons.append("含图-主体在图")
    if subj in ARTS: reasons.append("文科主观/材料题")
    if ESSAY_RE.search(s): reasons.append("作文要求条目")
    # A 强候选：理科、无图、无作文词、长度<=30
    strong = (not has_img) and subj not in ARTS and (not ESSAY_RE.search(s)) and len(s)<=30
    rows.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
      "学科":subj,"长度":len(s),"含图":int(has_img),"强候选":int(strong),
      "排除原因":"；".join(reasons),"在池":int(inpool),
      "答案":(r['answer'] or "")[:24].replace("\n"," "),"题干":s[:60],"卷名":(r['name'] or "")[:38]})
strong=[x for x in rows if x['强候选']==1]
print("总命中",len(rows),"强候选(A)",len(strong),"在池",sum(x['在池'] for x in strong))
print("A 学科",dict(collections.Counter(x['学科'] for x in strong)))
print("A 题型",dict(collections.Counter(x['题型'] for x in strong)))
print("A 在池学科",dict(collections.Counter(x['学科'] for x in strong if x['在池'])))
with open(r"data\export\题干半截悬空标点候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c.close()
