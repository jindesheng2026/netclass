# -*- coding: utf-8 -*-
"""#9 执行：DEL 物理删除 + IMG 挂 reparse_img 出池；FIX/KEEP 保留。
清单 purge_candidate_*.csv（bucket 列）。--dry 只统计；--apply 写库。
"""
import sqlite3, csv, sys, os, datetime, collections

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

import glob
src = sorted(glob.glob(os.path.join(ROOT, "data", "export", "purge_candidate_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
DEL = [r for r in rows if r["bucket"] == "DEL"]
IMG = [r for r in rows if r["bucket"] == "IMG"]
FIX = [r for r in rows if r["bucket"] == "FIX"]
KEEP = [r for r in rows if r["bucket"] == "KEEP"]
print(f"DEL {len(DEL)}  IMG {len(IMG)}  FIX {len(FIX)}  KEEP {len(KEEP)}")

REL = {"quality_flags":"qid","q_review_log":"qid","qc_baseline":"qid","question_fp":"qid",
"manual_block":"qid","q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
"golden_truth":"qid","answers":"question_id"}

if APPLY:
    now = datetime.datetime.now().isoformat(timespec="seconds")
    # 1. DEL 物理删除
    delids = [int(r["qid"]) for r in DEL]
    for i in range(0, len(delids), 1000):
        b = delids[i:i+1000]; h = ",".join("?" for _ in b)
        for t, col in REL.items():
            con.execute(f"delete from {t} where {col} in ({h})", b)
        con.execute(f"delete from questions where id in ({h})", b)
    con.commit()
    print("DEL 已删", len(delids))

    # 2. IMG 挂 reparse_img（保持 pickable=0）
    for r in IMG:
        qid, rid = int(r["qid"]), int(r["rid"])
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
            VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET active=1,
            rid=excluded.rid,sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,
            source=excluded.source""",
            (qid, rid, "reparse_img", 1, r["detail"][:200], now, "struct_scan"))
        con.execute("insert into q_review_log(qid,rid,code,action,detail,uid,at) values (?,?,?,?,?,?,?)",
                    (qid, rid, "S9", "reparse_img", "题干提及图但全文无图引用，待回原卷补图", "struct_scan", now))
    con.commit()
    print("IMG 挂标", len(IMG))

    q1 = lambda s: con.execute(s).fetchone()[0]
    print("剩余总题", q1("select count(*) from questions"),
          "| 在池", q1("select count(*) from questions where pickable=1"),
          "| 池外", q1("select count(*) from questions where pickable=0"))
    # 复核 DEL 残留
    left = 0
    for i in range(0, len(delids), 2000):
        b = delids[i:i+2000]; h = ",".join("?" for _ in b)
        left += con.execute(f"select count(*) from questions where id in ({h})", b).fetchone()[0]
    print("DEL 残留", left)
con.close()