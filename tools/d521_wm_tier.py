# -*- coding: utf-8 -*-
import sqlite3, os, re, collections, json
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis,q.images,f.detail
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='watermark_banner' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:[^】]*】")
FIGWORD=re.compile(u"如图|下图|上图|图\s*\d|示意图|如图所示|看图|读图|图示|电路图|坐标系|直方图|统计图|扇形图|折线图|条形图|示意图|装置图|实物图|光路图|受力图|几何图形|如图所示|观察图|图中|由图")
def media_files(rid):
    d=os.path.join(MED,str(rid))
    if not os.path.isdir(d): return []
    return [x for x in os.listdir(d) if os.path.isfile(os.path.join(d,x))]
grp=collections.Counter()
needfig_nopic,needfig_pic,nofig=[],[],[]
for r in rows:
    detail=r["detail"] or ""
    grp[detail.split(";")[0]]+=1
    blob=" ".join([r["stem"] or "",r["answer"] or "",r["analysis"] or "",r["options"] or ""])
    refs=IMG.findall(blob)
    files=media_files(r["rid"])
    hasfigword=bool(FIGWORD.search(r["stem"] or ""))
    if hasfigword or refs:
        if files: needfig_pic.append((r,len(files),len(refs)))
        else: needfig_nopic.append((r,len(files),len(refs)))
    else:
        nofig.append((r,len(files)))
print("detail 分型:",dict(grp))
print("\n需图+media有图:",len(needfig_pic)," 需图+media缺图:",len(needfig_nopic)," 无需图引导词:",len(nofig))
print("\n--- 无需图引导词（可清标候选）抽样 ---")
for r,nf in nofig[:15]:
    print("  #%d [%s] files=%d S=%s"%(r["id"],r["qtype"],nf,(r["stem"] or "")[:55].replace("\n"," ")))
print("\n--- 需图+有图 抽样 ---")
for r,nf,nr in needfig_pic[:8]:
    print("  #%d files=%d refs=%d S=%s"%(r["id"],nf,nr,(r["stem"] or "")[:45].replace("\n"," ")))
con.close()
