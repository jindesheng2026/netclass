# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, datetime
ROOT=r"E:\jin\netclass"; EXP=os.path.join(ROOT,"data","export"); DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.has_answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='ha_hold_review' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
CIRC=re.compile(u"[①-⑳⒈-⒛]"); STOP=re.compile(u"^(或|的|是|在|和|与|及|但|而|且|之|其|此|该|略|无|不|有|一|二|三|水|碳|乙|甲|丙|丁|小|大|多|少|上|下|左|右|前|后)$")
def nz(s): return re.sub(r"\s","",TAG.sub("",IMG.sub("",s or "")))
flip,hold=[],[]
for r in rows:
    core=nz(r["answer"]); han=len(re.findall(u"[一-龥]",core))
    has_num=bool(re.search(u"[0-9]",core)); has_let=bool(re.search(u"[A-Za-z]",core)); has_circ=bool(CIRC.search(core))
    if not re.sub(u"[。．，,；;：:、（）()【】√×对错是_＿？?．.·\-−+=/]","",core): hold.append(r); continue
    if re.fullmatch(u"[解答][:：]?|略?|暂无?|无?",core): hold.append(r); continue
    if has_circ: flip.append(r); continue
    if has_num or has_let or han>=2:
        ss=nz(r["stem"]); pref=sum(1 for k in range(min(12,len(core),len(ss))) if core[k]==ss[k]); sim=pref/max(1,min(12,len(core)))
        if han>15 and sim>=0.5: hold.append(r); continue
        flip.append(r); continue
    hold.append(r)
print("可翻",len(flip)," 留档",len(hold))
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d521_n_ha_flip.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","answer"])
    for r in flip: w.writerow([r["id"],r["rid"],r["qtype"],r["answer"]])
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r in flip:
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["rid"],r["stem"],r["answer"],None,"ha_hold_restore",tn))
        con.execute("UPDATE questions SET has_answer=1 WHERE id=?",(r["id"],))
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='ha_hold_review'",(r["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,active=1""",
        (r["id"],r["rid"],"ha_restore",0,"fill/solve 答案实质有值（数值/表达式/字母/序号组合/叙述），has_answer 0→1","qa","d521-n"))
    con.commit()
    print("已翻 ha=1",len(flip))
con.close()
