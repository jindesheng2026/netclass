# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# 核验出池
for i in [224577,224581,224587,224591,224593,224595,224597,224600]:
    r=con.execute("SELECT pickable FROM questions WHERE id=?",(i,)).fetchone()
    f=con.execute("SELECT sev FROM quality_flags WHERE qid=? AND flag='stem_answer_shell'",(i,)).fetchone()
    print("#%d pick=%s sev=%s"%(i,r["pickable"] if r else "删",f["sev"] if f else "?"))
# answer_lead_shell 分档
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='answer_lead_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
def med(rid):
    p=os.path.join(MED,str(rid)); return len(os.listdir(p)) if os.path.isdir(p) else -1
lead,good,shell=[],[],[]
for r in rows:
    a=(r["answer"] or "").strip(); refs=IMG.findall(r["stem"] or "")
    # 答案剥净引导词后是否有值
    core=re.sub(u"[解答：:，,。．；;、\s]","",a)
    if not core: shell.append(r)
    elif refs: good.append(r)
    else: lead.append(r)
print("\nanswer_lead_shell 总",len(rows)," 答案有值",len(good)," 纯引导词/空",len(shell)," 无图无值",len(lead))
print("--- 答案有值(误报)抽样 ---")
for r in good[:10]: print("  #%d A=%s S=%s"%(r["id"],repr((r["answer"] or "")[:25]),(r["stem"] or "")[:35].replace("\n"," ")))
con.close()
