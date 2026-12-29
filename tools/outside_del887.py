# -*- coding: utf-8 -*-
"""第八轮删除三批池外坏题：anl_swallow 3 + next_q 无答案 857 + has_ans 嵌答案 27。

口径：全池外；删除前全字段题面备份；分批清十张关联表再删 questions；media 不删；
残留 + 孤儿复核；q_review_log 记 DEL。用法：python outside_del887.py --dry | --apply
"""
import sqlite3, csv, os, sys, datetime, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

REL = {"quality_flags": "qid", "q_review_log": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}

bucket = list(csv.DictReader(open(os.path.join(EXP, "outside_bucket_20261217_1439.csv"), encoding="utf-8-sig")))
tk = list(csv.DictReader(open(os.path.join(EXP, "outside_tightkeep_20261217_1443.csv"), encoding="utf-8-sig")))

def ans_empty(q):
    d = con.execute("SELECT answer FROM questions WHERE id=?", (q,)).fetchone()
    return d is None or not (d[0] or "").strip()

sw = [r["qid"] for r in bucket if r["bucket"] == "FIX" and r["flag"] == "anl_swallow"]
nextq_no = [r["qid"] for r in tk if "next_q" in r["tight"] and ans_empty(r["qid"])]
embed = [r["qid"] for r in tk if "嵌答案" in r["tight"]]

groups = {"anl_swallow": sw, "next_q_noans": nextq_no, "embed_ans": embed}
ids, grp = [], {}
for g, qs in groups.items():
    for q in qs:
        if q not in grp:
            grp[q] = g; ids.append(q)

# 现存/池别核对
ph = ",".join("?" * len(ids))
alive = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", ids).fetchone()[0]
pool = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph}) AND pickable=1", ids).fetchone()[0]
print("待删", len(ids), "现存", alive, "在池", pool, "池外", alive - pool)
print("分组", {g: len(v) for g, v in groups.items()})

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"outside_del887_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "group", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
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
for i in range(0, len(ids), 1000):
    b = ids[i:i + 1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})", b)
con.commit()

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
