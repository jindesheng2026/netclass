# -*- coding: utf-8 -*-
"""D505 G hard 碎片图题留档：挂 frag_fig flag，不删、不改池别。
回源看图重建不可行（符号在矢量层，历史死路）；题干主体多完整，属缺图/符号缺口。
终核现存/在池/golden/answers → 不重复插 flag → q_review_log 留痕。用法：--dry | --apply"""
import sqlite3, csv, os, sys, datetime

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
LEDGER = os.path.join(EXP, "d505_g_smallimg.csv")
APPLY = "--apply" in sys.argv

hard = {}
for r in csv.DictReader(open(LEDGER, encoding="utf-8-sig")):
    if not r["reason"].startswith("frag"): continue
    w, h = r["size"].split("x")
    if int(w) <= 8 or int(h) <= 8:
        hard[int(r["qid"])] = r["img"]
ids = list(hard.keys())
print("G hard 题", len(ids))

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

alive = pool = g = a = 0
for i in range(0, len(ids), 900):
    b = ids[i:i+900]; ph = ",".join("?"*len(b))
    alive += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", b).fetchone()[0]
    pool += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph}) AND pickable=1", b).fetchone()[0]
    g += con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({ph})", b).fetchone()[0]
    a += con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({ph})", b).fetchone()[0]
print("现存", alive, "在池", pool, "| golden", g, "answers", a)
if alive != len(ids) or g or a:
    print("中止：现存不符或存在护栏绑定，未写库"); con.close(); sys.exit(1)

# 已有 frag_fig 的 qid（避免重复）
existing = set(x[0] for x in con.execute(
    "SELECT qid FROM quality_flags WHERE flag='frag_fig'"))
todo = [q for q in ids if q not in existing]
print("待挂 flag", len(todo), "已有", len(ids)-len(todo))

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
ins = 0
for q in todo:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()[0]
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (q, rid, "frag_fig", 2,
                 "像素碎片图 %s（w/h≤8），符号/小图缺口，回源重建不可行" % hard[q],
                 now, "d505", 0))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "FLAG", "frag_fig", "碎片图缺口留档，不回池不删", 2, now))
    ins += 1
con.commit()
print("已挂 frag_fig", ins)
# 复核
n = con.execute("SELECT count(*) FROM quality_flags WHERE flag='frag_fig'").fetchone()[0]
print("现存 frag_fig flag 总数", n)
con.close()
