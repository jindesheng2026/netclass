# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, time
ROOT=r"E:\jin\netclass"; EXP=os.path.join(ROOT,"data","export")
DB=os.path.join(ROOT,"data","app.db")
DRY=os.environ.get("DRY","1")=="1"
con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='tail_relic_clean' AND q.pickable=1 ORDER BY q.id""").fetchall()

RESID=re.compile(u"选考题|共\s*45\s*分|答题卡|装订线|密封线|准考证|模拟考试|（本题满分|（\s*\d+\s*分）|【\s*(?:知识点|难度|解析|答案|考点)\s*】|解析版|汇编|易错题")
GARB=re.compile(u"[æçöüèéàâîï]")
IMG=re.compile(u"【IMG:[^】]*】")
# 人工复核后强制留档：重复单字符存疑 / 符号塌陷+悬空
HOLD={1884338,1898639}
def nz(s): return re.sub(r"\s","",IMG.sub("",s or ""))

clean,hold=[],[]
for r in rows:
    b=r["answer"] or ""; a=nz(b); ss=nz(r["stem"])
    han=len(re.findall(u"[一-龥]",b))
    if not a: hold.append(r); continue
    pref=0
    for k in range(min(12,len(a),len(ss))):
        if a[k]==ss[k]: pref+=1
    sim=pref/max(1,min(12,len(a),len(ss)))
    if sim>=0.5 or han>60 or r["id"] in HOLD or RESID.search(b) or GARB.search(b):
        hold.append(r); continue
    head_open=bool(re.match(u"^[．。，,；;：:、（）()【】\s]",b))
    core=re.sub(u"[。．，,；;：:、（）()【】\s°π∥≠＝=+\-−×÷/]","",a)
    if head_open and len(core)<=2 and not re.search(u"[0-9一-龥]",core):
        hold.append(r); continue
    clean.append(r)

print("clean 清标",len(clean)," 留档",len(hold))
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d521_tail_clean.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","answer"])
    for r in clean: w.writerow([r["id"],r["rid"],r["answer"]])
for r in clean: print("  C #%d %s"%(r["id"],repr((r["answer"] or "")[:40])))
con.close()

if DRY:
    print("\n[DRY] 未写库"); sys.exit(0)

con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
n=0
for r in clean:
    con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='tail_relic_clean'",(r["id"],))
    n+=1
con.commit()
print("清过期 tail_relic_clean 标",n)
con.close()
