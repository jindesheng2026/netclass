# -*- coding: utf-8 -*-
import sqlite3, os, re, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='ha_hold_review' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
def nz(s): return re.sub(r"\s","",TAG.sub("",IMG.sub("",s or "")))
frag=collections.defaultdict(list)
for r in rows:
    core=nz(r["answer"]); han=len(re.findall(u"[一-龥]",core))
    has_num=bool(re.search(u"[0-9]",core)); has_let=bool(re.search(u"[A-Za-z]",core))
    if not re.sub(u"[。．，,；;：:、（）()【】√×对错是_＿？?．.·\-−+=/]","",core): frag["空占位"].append(r); continue
    if re.fullmatch(u"[解答][:：]?|略?|暂无?|无?",core): frag["引导词"].append(r); continue
    if has_num or has_let or han>=2:
        ss=nz(r["stem"]); pref=sum(1 for k in range(min(12,len(core),len(ss))) if core[k]==ss[k])
        sim=pref/max(1,min(12,len(core)))
        if han>15 and sim>=0.5: frag["串题"].append(r)
        else: frag["可翻"].append(r)
    else:
        if re.fullmatch(u"[一-龥]",core): frag["单汉字"].append(r)
        elif re.fullmatch(u"[=<>≤≥≠＞＜±+\-−×÷／ /．.、，,；;]+",core): frag["符号序列"].append(r)
        else: frag["其他残片"].append(r)
for k,v in frag.items(): print(k,len(v))
print("\n--- 单汉字 ---")
for r in frag["单汉字"][:20]: print("  #%d [%s] A=%s S=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:10]),(r["stem"] or "")[:30].replace("\n"," ")))
print("\n--- 符号序列 ---")
for r in frag["符号序列"][:15]: print("  #%d [%s] A=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:15])))
print("\n--- 其他残片 ---")
for r in frag["其他残片"][:15]: print("  #%d [%s] A=%s S=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:20]),(r["stem"] or "")[:30].replace("\n"," ")))
con.close()
