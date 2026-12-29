# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.active=1 AND f.flag='answer_relic_roll'""").fetchall()
KN=re.compile(u"【知识点】")
PAGE=re.compile(u"页\s*$|解析版|必刷|真题百题|百练通关|分层练习|分层练习|·期中|·期末|专题\s*\d|人教|北师大|苏科")
IMG=re.compile(u"【IMG:([^】]*)】")
cat=collections.Counter(); purekn=[]; knrows=[]; page=[]; stemlike=[]
for x in rows:
    a=(x["answer"] or "").strip()
    haskn=bool(KN.search(a)); haspage=bool(PAGE.search(a))
    head=KN.split(a)[0].strip()
    # 纯知识点：剥掉【知识点】后前部为空（去图/标点/括号后无值）
    head_noimg=IMG.sub("",head)
    head_clean=re.sub(u"[\\s（）()、，,．.：:；;_-]", "", head_noimg)
    if not head_clean and not IMG.search(head):
        cat["纯知识点无答案"]+=1; purekn.append(x); continue
    if KN.search(a):
        cat["知识点标签可剥尾"]+=1; knrows.append(x)
    elif haspage:
        cat["卷名页脚残留"]+=1; page.append(x)
    else:
        cat["串入题干/解析"]+=1; stemlike.append(x)
print("总",len(rows)); print(dict(cat))
print("\n--- 知识点可剥尾 抽样 ---")
for x in knrows[:12]:
    head=KN.split(x["answer"])[0].strip()
    print("  #%d 前=%s | 尾=%s"%(x["id"],repr(head[:30]),repr(KN.split(x["answer"])[1][:40])))
print("\n--- 卷名页脚 抽样 ---")
for x in page[:10]:
    print("  #%d ans=%s"%(x["id"],repr((x["answer"] or "")[:80])))
print("\n--- 串入题干/解析 抽样 ---")
for x in stemlike[:10]:
    print("  #%d [%s] ans=%s"%(x["id"],x["qtype"],repr((x["answer"] or "")[:70])))
con.close()
