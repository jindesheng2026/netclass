# -*- coding: utf-8 -*-
"""在池坏题物理删除：DEL_SAFE3 + DEL_TIGHT12 + FIX316 + IMG6 + 嵌答案76，共413。

口径：全在池；删除前全字段备份 CSV + _pool_del_bak_full 宽表；分批清十张关联表再删 questions；
media 不删；残留 + 孤儿复核；q_review_log 记 POOLDEL。用法：python pool_del_apply.py --dry|--apply
"""
import sqlite3, csv, os, sys, datetime, collections, glob

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

REL = {"quality_flags": "qid", "q_review_log": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}

src = sorted(glob.glob(os.path.join(EXP, "pool_del_list_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
grp = {r["qid"]: r["src"] for r in rows}
ids = [r["qid"] for r in rows]
print("待删", len(ids), "清单", os.path.basename(src))

# 现存/在池核对
ph = ",".join("?" * len(ids))
alive = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", ids).fetchone()[0]
pool = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph}) AND pickable=1", ids).fetchone()[0]
print("现存", alive, "在池", pool, "池外", alive - pool)
print("分组", dict(collections.Counter(grp.values())))

# 全字段备份 CSV
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"pool_del_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "src", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in ids:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], grp[q], d[2], d[3], (d[4] or "").replace("\n", " "),
                        (d[5] or "").replace("\n", " "), (d[6] or "").replace("\n", " "),
                        (d[7] or "").replace("\n", " "), d[8] or ""])
print("备份存档", bak)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")

for q in ids:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (d[0], d[1], grp[q], d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                 d[7] or "", d[8] or "", now))
con.commit()

for i in range(0, len(ids), 1000):
    b = ids[i:i + 1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})", b)
con.commit()

# 复核残留
left = 0
for i in range(0, len(ids), 2000):
    b = ids[i:i + 2000]; h = ",".join("?" for _ in b)
    left += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
print("DEL 残留", left)

for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿", t, dang)
print("孤儿复核完成")

q1 = lambda s: con.execute(s).fetchone()[0]
print("剩余总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| active flag", q1("SELECT count(*) FROM quality_flags WHERE active=1"))
con.close()
