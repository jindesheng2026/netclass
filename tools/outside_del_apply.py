# -*- coding: utf-8 -*-
"""执行 outside_del 清单物理删除（池外低误伤坏题 2,330）。

流程：读 outside_del_*.csv → 全字段题面备份存档 → 分批清十张关联表 → DELETE questions；
media 图片不删；删除后残留 + 孤儿复核；终盘统计。用法：python outside_del_apply.py --dry|--apply
"""
import sqlite3, csv, os, sys, datetime, collections

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
EXPORT = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

REL = {"quality_flags": "qid", "q_review_log": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}

import glob
src = sorted(glob.glob(os.path.join(ROOT, "data", "export", "outside_del_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
ids = [r["qid"] for r in rows]
print("待删", len(ids), "清单", os.path.basename(src))

# 全字段备份存档
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXPORT, f"outside_del_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "pickable", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images", "flag"])
    for qid in ids:
        d = con.execute("""SELECT id,resource_id,pickable,qtype,has_answer,stem,options,answer,analysis,images
            FROM questions WHERE id=?""", (qid,)).fetchone()
        if d:
            w.writerow([d[0], d[1], d[2], d[3], d[4], (d[5] or "").replace("\n", " "),
                        (d[6] or "").replace("\n", " "), (d[7] or "").replace("\n", " "),
                        (d[8] or "").replace("\n", " "), d[9] or "", ""])
print("备份存档", bak)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

for i in range(0, len(ids), 1000):
    b = ids[i:i + 1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"delete from {t} where {col} in ({h})", b)
    con.execute(f"delete from questions where id in ({h})", b)
con.commit()
print("已删", len(ids))

left = 0
for i in range(0, len(ids), 2000):
    b = ids[i:i + 2000]; h = ",".join("?" for _ in b)
    left += con.execute(f"select count(*) from questions where id in ({h})", b).fetchone()[0]
print("DEL 残留", left)

for t, col in REL.items():
    dang = con.execute(f"select count(*) from {t} where not exists "
                       f"(select 1 from questions q where q.id={t}.{col})").fetchone()[0]
    if dang:
        print("  孤儿", t, dang)
print("孤儿复核完成")

q1 = lambda s: con.execute(s).fetchone()[0]
print("剩余总题", q1("select count(*) from questions"),
      "| 在池", q1("select count(*) from questions where pickable=1"),
      "| 池外", q1("select count(*) from questions where pickable=0"))
print("剩余 active flag", q1("select count(*) from quality_flags where active=1"))
con.close()
