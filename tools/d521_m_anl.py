# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='analysis_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
def med(rid):
    p=os.path.join(MED,str(rid)); return set(os.listdir(p)) if os.path.isdir(p) else set()
ans_ok,ans_empty,badbody=[],[],[]
for r in rows:
    a=(r["answer"] or "").strip(); n=(r["analysis"] or "").strip()
    refs=IMG.findall(r["stem"] or ""); fs=med(r["rid"])
    miss=[x for x in refs if x not in fs]
    if not a:
        ans_empty.append(r)
    else:
        ans_ok.append(r)
print("analysis_shell 总",len(rows)," 答案正常(缺解析留档)",len(ans_ok)," 答案也空",len(ans_empty))
print("\n--- 答案也空 抽样 ---")
for r in ans_empty[:15]:
    print("  #%d [%s] A=%s N=%s S=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:15]),repr((r["analysis"] or "")[:15]),(r["stem"] or "")[:35].replace("\n"," ")))
con.close()
