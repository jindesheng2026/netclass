# -*- coding: utf-8 -*-
"""删除后独立复核：questions 残留、OUTDEL 留痕、宽表备份、九表指向已删题残留。"""
import sqlite3, csv, os, glob
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)

def load(pat):
    cs = [x for x in glob.glob(os.path.join(EXP, pat)) if not any(k in x for k in ("keep", "final", "bak"))]
    return list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
fix = load("outside_fix_20*.csv"); dele = load("outside_del_20*.csv")
ids = list({r["qid"] for r in fix + dele})
ph = ",".join("?" for _ in ids)

print("questions 残留:", con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", ids).fetchone()[0])
print("OUTDEL 留痕:", con.execute("SELECT count(*) FROM q_review_log WHERE code='OUTDEL'").fetchone()[0])
print("宽表备份条数:", con.execute("SELECT count(*) FROM _pool_del_bak_full WHERE src LIKE 'FIX_%' OR src LIKE 'DEL_%'").fetchone()[0])

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}
for t, col in REL.items():
    n = con.execute(f"SELECT count(*) FROM {t} WHERE {col} IN ({ph})", ids).fetchone()[0]
    if n: print("  关联残留", t, n)
print("九表指向已删题残留复核完成")

# 历史留痕保留情况（D502SUP 等）
for c in ("D502SUP", "D502IH", "POOLDEL"):
    n = con.execute("SELECT count(*) FROM q_review_log WHERE code=?", (c,)).fetchone()[0]
    print("历史留痕", c, n)
q1 = lambda s: con.execute(s).fetchone()[0]
print("终盘 总", q1("SELECT count(*) FROM questions"),
      "在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "池外", q1("SELECT count(*) FROM questions WHERE pickable=0"))
con.close()
