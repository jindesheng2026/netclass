# -*- coding: utf-8 -*-
"""保留集瑕疵 1,098 物理删除：warn 1,095（长材料/上标平铺/误报/悬空引导）+ mixed_tail 3。
分批规避 SQL 变量上限；备份 CSV + _pool_del_bak_full；清九表；OUTDEL 留痕；复核。
用法：--dry | --apply"""
import sqlite3, csv, os, sys, datetime, glob, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}

cs = [x for x in glob.glob(os.path.join(EXP, "keep_review_del_20*.csv")) if "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
grp = {r["qid"]: r["kind"].split(":")[0] for r in rows}
ids = list(grp.keys())
print("待删", len(ids), "原因", dict(collections.Counter(grp.values())))

alive = 0; pool = 0
for i in range(0, len(ids), 900):
    b = ids[i:i+900]; h = ",".join("?" for _ in b)
    alive += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
    pool += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1", b).fetchone()[0]
print("现存", alive, "在池异常", pool)
if pool:
    print("中止：存在在池题，未写库"); con.close(); sys.exit(1)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"keep_review_del_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "reason", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in ids:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], grp[q], d[2], d[3], (d[4] or "").replace("\n", " "),
                        (d[5] or "").replace("\n", " "), (d[6] or "").replace("\n", " "),
                        (d[7] or "").replace("\n", " "), d[8] or ""])
print("备份 CSV", bak)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
nb = 0
for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]
    for q in b:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if not d: continue
        con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                    (d[0], d[1], grp[q], d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                     d[7] or "", d[8] or "", now))
        nb += 1
    con.commit()
print("宽表备份", nb)

for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
con.commit()

for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]
    for q in b:
        rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
        rid = rid[0] if rid else None
        con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                       VALUES(?,?,?,?,?,?,?)""",
                    (q, rid, "OUTDEL", "keep_review", f"保留集瑕疵删除/{grp[q]}", 2, now))
con.commit()

for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]; h = ",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})", b)
con.commit()

left = 0
for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]; h = ",".join("?" for _ in b)
    left += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
print("DEL 残留", left)
for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿", t, dang)
q1 = lambda s: con.execute(s).fetchone()[0]
print("剩余总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| active flag", q1("SELECT count(*) FROM quality_flags WHERE active=1"))
con.close()
