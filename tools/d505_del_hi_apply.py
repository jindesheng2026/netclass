# -*- coding: utf-8 -*-
"""D505 高置信档物理删除：分类台账 d505_hi_classify_<stamp>.csv 的 633 道（在池 463 / 池外 170）。
规则可修性判定：img_close/strip_ans/mixed_tail 预判 0；源 PDF 文本层字母本身 cmap 乱码，重解析不可救。
流程：dry 终核 → CSV+宽表备份 → 清九表 → OUTDEL 留痕 → 分批物理删 → 残留/孤儿/终盘复核。用法：--dry | --apply"""
import sqlite3, csv, os, sys, datetime, collections, io, glob

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
# 取最新一份高置信分类台账
cands = sorted(glob.glob(os.path.join(EXP, "d505_hi_classify_*.csv")))
PLAN = cands[-1]
APPLY = "--apply" in sys.argv

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid",
       "answers": "question_id"}
EXEMPT = {"1203066", "1202862", "1048129", "143400", "807060"}

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.row_factory = sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")

plan = list(csv.DictReader(io.open(PLAN, encoding="utf-8-sig")))
ids = [int(r["qid"]) for r in plan]
print("台账", os.path.basename(PLAN))
print("待删", len(ids), "唯一", len(set(ids)))

# 终核
alive = pool = g = a = 0; missing = []; hit_ex = []
for i in range(0, len(ids), 900):
    b = ids[i:i+900]; h = ",".join("?" for _ in b)
    db = con.execute(f"SELECT id,pickable FROM questions WHERE id IN ({h})", b).fetchall()
    alive += len(db); pool += sum(1 for x in db if x["pickable"] == 1)
    dbids = {x["id"] for x in db}; missing += [q for q in b if q not in dbids]
    g += con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})", b).fetchone()[0]
    a += con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({h})", b).fetchone()[0]
    hit_ex += [q for q in b if str(q) in EXEMPT]
print("现存", alive, "在池", pool, "池外", alive-pool, "| 缺失", len(missing), missing[:10])
print("golden", g, "answers", a, "| 豁免", hit_ex)
if alive != len(ids) or g or a or hit_ex:
    print("中止：现存不符 / golden-answers 绑定 / 命中豁免，未写库"); con.close(); sys.exit(1)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"d505_hi633_bak_{stamp}.csv")
with io.open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "sub", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in ids:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], "A_text_collapse", d[2], d[3], (d[4] or "").replace("\n", " "),
                        (d[5] or "").replace("\n", " "), (d[6] or "").replace("\n", " "),
                        (d[7] or "").replace("\n", " "), d[8] or ""])
print("备份 CSV", bak)

lst = os.path.join(EXP, f"d505_hi633_del_list_{stamp}.csv")
with io.open(lst, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp); w.writerow(["qid", "rid", "sub", "qtype", "pickable", "subject"])
    for r in plan:
        w.writerow([r["qid"], r["rid"], "A_text_collapse", r["qtype"], r["pickable"], "数学"])
print("删除清单", lst)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")

nb = 0
for q in ids:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (d[0], d[1], "d505_hi/A_text_collapse", d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                 d[7] or "", d[8] or "", now))
    nb += 1
con.commit(); print("宽表备份", nb)

for i in range(0, len(ids), 1000):
    b = ids[i:i+1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
con.commit()

for q in ids:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
    rid = rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "OUTDEL", "d505_del_hi", "几何字母塌陷高置信删除/A_text_collapse", 2, now))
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
