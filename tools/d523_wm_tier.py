# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
IMGDEP=re.compile(u"如图|图中|下图|上图|右图|左图|图\d|见图|下表|上表|图所示|示意图|装置图|平面示意|坐标系内|三角形内|如图所示|表格来表示|表格来表示|斜线|阶梯分界线|观察图|根据图")
def body(s):
    s=IMG.sub("",s or "")
    return re.sub(u"[\s．。；,、/：:（）()【】\-—_=＋+×÷°%²³①-⑳]","",s)
need_img=[]; self_sufficient=[]
for r in rows:
    allf=(r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or "")+(r["options"] or "")
    refs=IMG.findall(allf)
    dep=bool(IMGDEP.search(r["stem"] or ""))
    if refs: need_img.append((r,"refs在位"))
    elif dep: need_img.append((r,"图依赖词"))
    else: self_sufficient.append(r)
print("需图留档",len(need_img)," 自足误标",len(self_sufficient))
print("\n--- 自足误标候选 ---")
for r in self_sufficient:
    print("  #%d rid=%s [%s] S=%s | A=%s"%(r["id"],r["resource_id"],r["qtype"],
        (r["stem"] or "")[:40].replace("\n"," "),(r["answer"] or "")[:16].replace("\n"," ")))
con.close()
