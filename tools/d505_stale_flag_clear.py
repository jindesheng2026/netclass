# -*- coding: utf-8 -*-
"""清过期坏族 flag：ans_is_stem / empty_stem / ans_paper 在池残留，qa.check_q 复算未命中即清标留档。
旧标与当前判据脱节，不据旧标出池/删除。备份 _gate_flag_bak，q_review_log 留痕。用法 --dry|--apply"""
import sqlite3, sys, os, time
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
FLAGS = ("ans_is_stem", "empty_stem", "ans_paper")
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

stale, real = [], []
for flag in FLAGS:
    qids = [x[0] for x in con.execute(
        "SELECT f.qid FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.flag=? AND q.pickable=1",
        (flag,))]
    for q in qids:
        d = con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE id=?", (q,)).fetchone()
        if not d: continue
        qd = dict(d); qd["_subject"] = ""
        hits = {h[0] for h in qa.check_q(qd)}
        if flag in hits:
            real.append((q, flag))
        else:
            stale.append((q, d["resource_id"], flag))

print("过期清标", len(stale), "| 复算真坏保留", len(real))
for q, rid, f in stale[:10]:
    print("  清", q, f)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _gate_flag_bak(qid INTEGER,flag TEXT,at TEXT,PRIMARY KEY(qid,flag))""")
for q, rid, f in stale:
    con.execute("INSERT OR REPLACE INTO _gate_flag_bak VALUES(?,?,?)", (q, f, now))
    con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag=?", (q, f))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (q, rid, "FLAGCLR", f, "复算未命中清过期旧标", 2, now))
con.commit()
left = con.execute("""SELECT count(*) FROM quality_flags f JOIN questions q ON q.id=f.qid
                      WHERE f.flag IN (%s) AND q.pickable=1 AND f.active=1""" % ",".join("?"*len(FLAGS)), FLAGS).fetchone()[0]
print("清标后在池 active 残留", left)
con.close()
