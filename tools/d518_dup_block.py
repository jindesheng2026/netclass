# -*- coding: utf-8 -*-
"""D518 卷内重复副本：备份 _d518_bak + issue_r12_dup sev1 出池。DRY=1 清单；DRY=0 写库。"""
import sqlite3, os, sys, csv, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
DRY=os.environ.get("DRY","1")=="1"
sys.path.insert(0,ROOT); import qa

safe=list(csv.DictReader(open(os.path.join(EXP,"d518_dup_safe.csv"),encoding="utf-8-sig")))
if DRY:
    con=sqlite3.connect("file:%s?mode=ro"%DB,uri=True)
else:
    con=sqlite3.connect(DB,timeout=120); con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
findings=[]
for r in safe:
    qid=int(r["qid"]); rid=int(r["rid"]); keep=int(r["keep"])
    q=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print("缺题",qid); continue
    findings.append({"qid":qid,"rid":rid,"flag":"issue_r12_dup","sev":1,
        "detail":"卷内重复副本（与本卷 #%d 题干选项全同，保留完整度更高的主条）"%keep})
print("待出池重复副本:",len(findings))
for f in findings[:8]:
    print("  #%d rid=%s 保#%s"%(f["qid"],f["rid"],[x["keep"] for x in safe if int(x["qid"])==f["qid"]][0]))
if DRY: con.close(); sys.exit()

ts=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
for f in findings:
    q=con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(f["qid"],)).fetchone()
    con.execute("INSERT INTO _d518_bak VALUES(?,?,?,?,?,?,?)",
                (f["qid"],f["rid"],q["stem"],q["answer"],q["analysis"],f["flag"],ts))
qa.save(con,findings,source="d518")
con.commit(); con.close()
print("已备份并出池:",len(findings))
