# -*- coding: utf-8 -*-
"""D504 从严删除：r07_no_opt 57（选择题选项在图、options 空、救不回）+ r05_notice 1（答题卡须知残片，真题干丢失）。
r01_frag_double_empty 83 规则区分不可靠，本轮留档不删。
流程：dry 终核现存/池别/golden/answers 护栏 → CSV + 宽表备份 → 清九表 → OUTDEL 留痕 →
分批物理删 → 残留/孤儿/终盘复核。用法：--dry | --apply"""
import sqlite3, csv, os, sys, datetime, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
PLAN = os.path.join(EXP, "del_plan_20261217_1931.csv")
APPLY = "--apply" in sys.argv
KEEP_REASON = {"r01_frag_double_empty"}   # 留档，不删
DEL_REASON = {"r07_no_opt", "r05_notice"}

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid",
       "answers": "question_id"}

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

plan = list(csv.DictReader(open(PLAN, encoding="utf-8-sig")))
del_map = {r["qid"]: r["reason"] for r in plan if r["reason"] in DEL_REASON}
keep = [r["qid"] for r in plan if r["reason"] in KEEP_REASON]
ids = list(del_map.keys())
print("待删", len(ids), collections.Counter(del_map.values()), "| 留档 r01", len(keep))

# 终核：现存 + 池别 + 护栏绑定
alive = pool = g = a = 0
for i in range(0, len(ids), 900):
    b = ids[i:i+900]; h = ",".join("?" for _ in b)
    alive += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
    pool += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1", b).fetchone()[0]
    g += con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})", b).fetchone()[0]
    a += con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({h})", b).fetchone()[0]
print("现存", alive, "在池", pool, "池外", alive-pool, "| golden", g, "answers", a)
if alive != len(ids) or g or a:
    print("中止：现存不符或存在 golden/answers 护栏绑定，未写库"); con.close(); sys.exit(1)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"d504_del58_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "reason", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in ids:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], del_map[q], d[2], d[3], (d[4] or "").replace("\n", " "),
                        (d[5] or "").replace("\n", " "), (d[6] or "").replace("\n", " "),
                        (d[7] or "").replace("\n", " "), d[8] or ""])
print("备份 CSV", bak)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")

# 1) 宽表备份
nb = 0
for q in ids:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (d[0], d[1], del_map[q], d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                 d[7] or "", d[8] or "", now))
    nb += 1
con.commit(); print("宽表备份", nb)

# 2) 清九表关联
for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
con.commit()

# 3) OUTDEL 留痕（q_review_log 历史留痕不当孤儿删）
for q in ids:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
    rid = rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "OUTDEL", "d504_del58", f"从严删除/{del_map[q]}", 2, now))
con.commit()

# 4) 分批物理删除
for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]; h = ",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})", b)
con.commit()

# 5) 复核残留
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
