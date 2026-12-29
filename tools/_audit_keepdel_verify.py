# -*- coding: utf-8 -*-
import sqlite3, csv, os, glob
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_del901_20*.csv")) if "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
ids = [r["qid"] for r in rows]
ph = ",".join("?" for _ in ids)
print("删除清单", len(ids))
print("questions 残留:", con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", ids).fetchone()[0])
print("OUTDEL 留痕:", con.execute("SELECT count(*) FROM q_review_log WHERE code='OUTDEL'").fetchone()[0])

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}
for t, col in REL.items():
    n = con.execute(f"SELECT count(*) FROM {t} WHERE {col} IN ({ph})", ids).fetchone()[0]
    if n: print("  关联残留", t, n)
print("九表残留复核完成")
for c in ("D502SUP", "D502IH", "POOLDEL", "OUTDEL"):
    print("历史留痕", c, con.execute("SELECT count(*) FROM q_review_log WHERE code=?", (c,)).fetchone()[0])
q1 = lambda s: con.execute(s).fetchone()[0]
print("终盘 总", q1("SELECT count(*) FROM questions"),
      "在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "池外", q1("SELECT count(*) FROM questions WHERE pickable=0"))
con.close()
