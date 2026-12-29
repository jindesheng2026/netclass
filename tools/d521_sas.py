# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='stem_answer_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
ASK=re.compile(u"求|问|计算|化简|选择|填空|判断|如图|已知|下列|多少|为什么|画出|比较|解方程|解不等式|求证|证明|列式|看图|读表|根据材料|阅读下文|短文|对话|听录音|填空|填序号|选择正确|错误的是|正确的是|图中|表中|实验|探究|怎样|哪几|几点|几分之|计算出|求出")
def files(rid):
    d=os.path.join(MED,str(rid)); return set(os.listdir(d)) if os.path.isdir(d) else set()
bad,clean=[],[]
for r in rows:
    s=r["stem"] or ""; a=(r["answer"] or "").strip(); n=(r["analysis"] or "").strip()
    opts=r["options"] or "[]"
    refs=IMG.findall(s)
    ask=bool(ASK.search(s))
    empty_fields = (not a) and (not n) and opts in ("[]","","null")
    fs=files(r["rid"])
    miss=[fn for fn in refs if fn not in fs]
    if empty_fields and not ask and not refs:
        bad.append(r)
    elif empty_fields and not ask and refs and not miss:
        clean.append((r,"有图待核"))
    else:
        clean.append((r,"题干有提问/有答案"))
print("坏题候选(三字段空+无提问+无图)",len(bad))
print("留档/清标候选",len(clean))
print("\n--- 留档/清标候选 ---")
for r,tag in clean:
    print("  #%d [%s] %s S=%s"%(r["id"],r["qtype"],tag,(r["stem"] or "")[:55].replace("\n"," ")))
con.close()
