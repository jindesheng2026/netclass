# -*- coding: utf-8 -*-
"""池外 102 条物理删除：FIX_CLOSE31 + FIX_EMBED8 + DEL_*63。

口径：全池外；删除前全字段备份 CSV + _pool_del_bak_full 宽表；
清九张关联表（q_review_log 历史留痕保留，不删）；q_review_log 记 OUTDEL；
media 图片不删；残留 + 孤儿复核（q_review_log 不计孤儿）；终盘计数。
用法：python outside_del102_apply.py --dry | --apply
"""
import sqlite3, csv, os, sys, datetime, glob, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid",
       "answers": "question_id"}

def load(pat):
    cs = [x for x in glob.glob(os.path.join(EXP, pat)) if not any(k in x for k in ("keep", "final", "bak"))]
    return list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))

fix = load("outside_fix_20*.csv"); dele = load("outside_del_20*.csv")
grp = {}
for r in fix + dele:
    grp.setdefault(r["qid"], r["kind"])
ids = list(grp.keys())
print("待删", len(ids), "分组", dict(collections.Counter(grp.values())))

# 现存/池别终核
ph = ",".join("?" for _ in ids)
alive = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", ids).fetchone()[0]
pool = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph}) AND pickable=1", ids).fetchone()[0]
print("现存", alive, "池外", alive - pool, "在池异常", pool)
if pool:
    print("中止：存在在池题，未写库"); con.close(); sys.exit(1)

# 备份 CSV
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"outside_del102_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "kind", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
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

for q in ids:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (d[0], d[1], grp[q], d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                 d[7] or "", d[8] or "", now))
con.commit()

# 清九表关联（q_review_log 历史留痕保留）
for i in range(0, len(ids), 1000):
    b = ids[i:i + 1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
    # OUTDEL 留痕（保留历史记录之外，新增一条删除留痕）
for q in ids:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
    rid = rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "OUTDEL", "outside_del", f"池外坏题删除/{grp[q]}", 2, now))
con.commit()

con.execute(f"DELETE FROM questions WHERE id IN ({ph})", ids)
con.commit()

# 残留复核
left = 0
for i in range(0, len(ids), 2000):
    b = ids[i:i + 2000]; h = ",".join("?" for _ in b)
    left += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
print("DEL 残留", left)

# 九表孤儿复核（q_review_log 排除）
for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿", t, dang)
print("孤儿复核完成（q_review_log 留痕不计孤儿）")

q1 = lambda s: con.execute(s).fetchone()[0]
print("剩余总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| active flag", q1("SELECT count(*) FROM quality_flags WHERE active=1"))
con.close()
