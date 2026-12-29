# -*- coding: utf-8 -*-
"""d508 §193 解析题干错位从严删除：1842924 / 1848705。
1842924 rid731234：题干=最简真分数探究（串入别题），解析/ans=-2023相反数批量错配块，两套无关；
1848705 rid731615：题干=方程组迁移新解，解析=同卷选择题"不属于二元一次方程组"块，ans空占位；
两条均无题图可恢复。护栏：现存/在池/golden/answers/豁免/九表终核 → CSV+宽表备份 → 清九表 →
OUTDEL 留痕 → 物理删 → 残留/孤儿/大盘复核。用法 --dry|--apply"""
import sqlite3, csv, os, sys, datetime
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
IDS = [1842924, 1848705]
REASON = "stem_anl_mismatch"
EXEMPT = {1203066, 1202862, 1048129, 143400, 807060}
REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid",
       "answers": "question_id"}

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

alive = pool = g = a = 0
exempt = [i for i in IDS if i in EXEMPT]
for i in range(0, len(IDS), 900):
    b = IDS[i:i+900]; h = ",".join("?" for _ in b)
    alive += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
    pool += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1", b).fetchone()[0]
    g += con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})", b).fetchone()[0]
    a += con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({h})", b).fetchone()[0]
print("现存", alive, "在池", pool, "| golden", g, "answers", a, "| 豁免", exempt)
if alive != len(IDS) or pool != len(IDS) or g or a or exempt:
    print("中止：护栏不符，未写库"); con.close(); sys.exit(1)

# 九表绑定清点
for t, col in REL.items():
    n = con.execute(f"SELECT COUNT(*) FROM {t} WHERE {col} IN ({','.join('?' for _ in IDS)})", IDS).fetchone()[0]
    if n: print("  绑定", t, n)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"d508_mismatch_del_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "reason", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in IDS:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], REASON, d[2], d[3], (d[4] or "").replace("\n", " "),
                        (d[5] or "").replace("\n", " "), (d[6] or "").replace("\n", " "),
                        (d[7] or "").replace("\n", " "), d[8] or ""])
print("备份 CSV", bak)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
for q in IDS:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (d[0], d[1], REASON, d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                 d[7] or "", d[8] or "", now))
con.commit()

for i in range(0, len(IDS), 1000):
    b = IDS[i:i+1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
con.commit()

for q in IDS:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
    rid = rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "OUTDEL", "d508_mismatch_del", f"从严删除/{REASON}", 2, now))
con.commit()

for i in range(0, len(IDS), 1000):
    b = IDS[i:i+1000]; h = ",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})", b)
con.commit()

left = 0
for i in range(0, len(IDS), 1000):
    b = IDS[i:i+1000]; h = ",".join("?" for _ in b)
    left += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
print("DEL 残留", left)
for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿", t, dang)
q1 = lambda s: con.execute(s).fetchone()[0]
print("剩余总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"))
con.close()
