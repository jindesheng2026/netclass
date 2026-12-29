# -*- coding: utf-8 -*-
"""D507 line_break 变量字母换行塌陷留档挂标：check_q 复扫命中，sev2 入 GATE_KEEP，不删不改不回填。
active=0 留痕，q_review_log code=FLAG。用法 --dry（默认）| --apply"""
import sqlite3, os, sys, datetime, collections
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

hits = {}
n = 0
for r in con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    try:
        h = [x for x in qa.check_q(qd) if x[0] == "line_break"]
    except Exception:
        h = []
    if h:
        hits[r["id"]] = (r["resource_id"], h[0][2].get("detail", ""), r["pickable"])
    n += 1

existing = set(x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE flag='line_break'"))
todo = [q for q in hits if q not in existing]
by_pool = collections.Counter("在池" if hits[q][2] == 1 else "池外" for q in todo)
print("扫描", n, "| line_break 命中", len(hits), "| 已有留痕", len(hits)-len(todo), "| 待挂", len(todo), dict(by_pool))

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
ins = 0
for q in todo:
    rid, detail, _pk = hits[q]
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (q, rid, "line_break", 2, detail, now, "scan-q32", 0))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (q, rid, "FLAG", "line_break",
                                              "变量字母换行塌陷语义识别留档，不回填不删", 2, now))
    ins += 1
con.commit()
print("已挂", ins)
print("line_break 总数", con.execute("SELECT count(*) FROM quality_flags WHERE flag='line_break'").fetchone()[0])
con.close()
