# -*- coding: utf-8 -*-
"""第六轮：删除现存全部带 active flag 的残余题（用户确认"都删除"）。

当前仅 8 条：7 条 formula_img_pile（在池）+ 1 条 stem_next_q（池外残缺）。
清单存档题面全文；清十张关联表再删 questions；media 图片不删；残留 + 孤儿复核。
用法：python purge_residual8.py --dry | --apply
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

rows = con.execute("""
    select q.id, q.resource_id, q.pickable, q.qtype, q.has_answer,
           q.stem, q.options, q.answer, q.analysis, q.images,
           group_concat(distinct f.flag)
    from questions q join quality_flags f on f.qid=q.id and f.active=1
    group by q.id
""").fetchall()

ids = [r[0] for r in rows]
by_pool = collections.Counter("pool" if r[2] == 1 else "out" for r in rows)
by_flag = collections.Counter(r[10] for r in rows)
print("待删", len(ids), dict(by_pool), dict(by_flag))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
csv_path = os.path.join(EXPORT, f"purge_residual8_{stamp}.csv")
with open(csv_path, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "pickable", "qtype", "flags", "has_answer", "stem",
                "options", "answer", "analysis", "images"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[3], r[10], r[4], (r[5] or "").replace("\n", " "),
                    (r[6] or "").replace("\n", " "), (r[7] or "").replace("\n", " "),
                    (r[8] or "").replace("\n", " "), r[9] or ""])
print("清单存档", csv_path, len(rows))

if not APPLY:
    print("DRY（未写库）")
    con.close()
    sys.exit(0)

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
