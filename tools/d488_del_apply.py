# -*- coding: utf-8 -*-
"""D488 遗留强坏 2 条物理删除。
#2146724 rid743280 几何线名/角字母塌陷，源 PDF 文本层即 cmap 乱码，解析散落；
#2211426 rid740225 方程组本身丢失（源 .doc 未转 PDF），解析空。
规则不可救：题干求解条件残缺、无可用答案、解析空。护栏：golden/answers/豁免=0；九表关联删除时一清。
流程：dry 终核 → CSV+宽表备份 → 清九表 → OUTDEL 留痕 → 物理删 → 残留/孤儿/终盘复核。--dry|--apply"""
import sqlite3, csv, os, sys, datetime, io, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
IDS = [2146724, 2211426]
SUB = {"2146724": "B_geo_collapse", "2211426": "B_system_lost"}
APPLY = "--apply" in sys.argv

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid",
       "answers": "question_id"}
EXEMPT = {"1203066", "1202862", "1048129", "143400", "807060"}

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.row_factory = sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")

alive = pool = g = a = 0; missing = []; hit_ex = []; rel_hits = {}
for q in IDS:
    d = con.execute("SELECT id,pickable FROM questions WHERE id=?", (q,)).fetchone()
    if not d: missing.append(q); continue
    alive += 1; pool += d["pickable"] == 1
    g += con.execute("SELECT count(*) FROM golden_truth WHERE qid=?", (q,)).fetchone()[0]
    a += con.execute("SELECT count(*) FROM answers WHERE question_id=?", (q,)).fetchone()[0]
    if str(q) in EXEMPT: hit_ex.append(q)
    for t, col in REL.items():
        c = con.execute(f"SELECT count(*) FROM {t} WHERE {col}=?", (q,)).fetchone()[0]
        if c: rel_hits[t] = rel_hits.get(t, 0) + c
print("待删", len(IDS), "现存", alive, "在池", pool, "池外", alive-pool, "缺失", missing)
print("golden", g, "answers", a, "豁免", hit_ex, "九表关联", rel_hits)
if alive != len(IDS) or g or a or hit_ex:
    print("中止：护栏不符（golden/answers/豁免），未写库"); con.close(); sys.exit(1)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"d488_del_bak_{stamp}.csv")
with io.open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "sub", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in IDS:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], SUB[str(q)], d[2], d[3], (d[4] or "").replace("\n", " "),
                        (d[5] or "").replace("\n", " "), (d[6] or "").replace("\n", " "),
                        (d[7] or "").replace("\n", " "), d[8] or ""])
print("备份 CSV", bak)

if not APPLY:
    for q in IDS:
        d = con.execute("SELECT resource_id,qtype,stem,options,answer,analysis FROM questions WHERE id=?", (q,)).fetchone()
        print("  #%s rid=%s %s 答=%s 解析空=%s | %s" %
              (q, d["resource_id"], d["qtype"], (d["answer"] or "")[:16], not d["analysis"], (d["stem"] or "")[:40]))
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
nb = 0
for q in IDS:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d: continue
    con.execute("INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (d[0], d[1], "d488_del/" + SUB[str(q)], d[2], d[3], d[4] or "", d[5] or "",
                 d[6] or "", d[7] or "", d[8] or "", now))
    nb += 1
con.commit(); print("宽表备份", nb)

for t, col in REL.items():
    con.execute(f"DELETE FROM {t} WHERE {col} IN ({','.join('?'*len(IDS))})", IDS)
con.commit()

for q in IDS:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
    rid = rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "OUTDEL", "d488_del", "D488 遗留强坏删除/" + SUB[str(q)], 2, now))
con.commit()

con.execute(f"DELETE FROM questions WHERE id IN ({','.join('?'*len(IDS))})", IDS)
con.commit()

left = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({','.join('?'*len(IDS))})", IDS).fetchone()[0]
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
