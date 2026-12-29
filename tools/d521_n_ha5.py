# -*- coding: utf-8 -*-
import sqlite3, os, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='ha_hold_review' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
CIRC=re.compile(u"[①-⑳⒈-⒛]"); STOP=re.compile(u"^(或|的|是|在|和|与|及|但|而|且|之|其|此|该|略|无|不|有|一|二|三|水|碳|乙|甲|丙|丁|小|大|多|少|上|下|左|右|前|后)$")
def nz(s): return re.sub(r"\s","",TAG.sub("",IMG.sub("",s or "")))
flip,other=[],[]
for r in rows:
    core=nz(r["answer"]); han=len(re.findall(u"[一-龥]",core))
    has_num=bool(re.search(u"[0-9]",core)); has_let=bool(re.search(u"[A-Za-z]",core)); has_circ=bool(CIRC.search(core))
    if not re.sub(u"[。．，,；;：:、（）()【】√×对错是_＿？?．.·\-−+=/]","",core): other.append((r,"空占位")); continue
    if re.fullmatch(u"[解答][:：]?|略?|暂无?|无?",core): other.append((r,"引导词")); continue
    if has_circ: flip.append(r); continue
    if has_num or has_let or han>=2:
        ss=nz(r["stem"]); pref=sum(1 for k in range(min(12,len(core),len(ss))) if core[k]==ss[k]); sim=pref/max(1,min(12,len(core)))
        if han>15 and sim>=0.5: other.append((r,"串题")); continue
        flip.append(r); continue
    if re.fullmatch(u"[=<>≤≥≠＞＜±+\-−×÷／ /．.、，,；;]+",core): other.append((r,"符号序列")); continue
    if STOP.match(core) or re.fullmatch(u"[一-龥]",core): other.append((r,"单字残片")); continue
    other.append((r,"其他残片"))
random.seed(11)
print("=== 可翻抽样 20 ===")
for r in random.sample(flip,20):
    print("  #%d [%s] A=%s S=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:24]),(r["stem"] or "")[:30].replace("\n"," ")))
print("\n=== 其他残片全量 ===")
for r,t in other:
    if t=="其他残片": print("  #%d [%s] A=%s S=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:24]),(r["stem"] or "")[:30].replace("\n"," ")))
con.close()
