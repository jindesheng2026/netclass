# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='ha_hold_review' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
def nz(s): return re.sub(r"\s","",IMG.sub("",s or ""))
flip,hold=[],[]
for r in rows:
    a=r["answer"] or ""; core=nz(a)
    core=TAG.sub("",core)
    han=len(re.findall(u"[一-龥]",core))
    has_num=bool(re.search(u"[0-9]",core)); has_let=bool(re.search(u"[A-Za-z]",core))
    # 占位/空壳
    if not re.sub(u"[。．，,；;：:、（）()【】√××对错是_＿？?．.·\-−+=/]","",core):
        hold.append((r,"空占位")); continue
    if re.fullmatch(u"[解答][:：]?|略?|暂无?|无?",core):
        hold.append((r,"引导词")); continue
    if has_num or has_let or han>=2:
        # 答案段串题粗剔：长叙述且与题干前缀相似
        ss=nz(r["stem"]); pref=sum(1 for k in range(min(12,len(core),len(ss))) if core[k]==ss[k])
        sim=pref/max(1,min(12,len(core)))
        if han>15 and sim>=0.5:
            hold.append((r,"串题")); continue
        flip.append(r)
    else:
        hold.append((r,"残片"))
print("可翻 ha=1",len(flip)," 存疑留档",len(hold))
import collections
print(collections.Counter(t for _,t in hold))
print("\n--- 存疑抽样 ---")
for r,t in hold[:15]: print("  #%d [%s] %s A=%s"%(r["id"],r["qtype"],t,repr((r["answer"] or "")[:30])))
con.close()
