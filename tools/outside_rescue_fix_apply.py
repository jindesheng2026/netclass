# -*- coding: utf-8 -*-
"""RESCUE 6 条 analysis_mixed 安全清尾：截断「题型X」起的串题尾部。
写库前备份 _outside_fix_bak，q_review_log 记 OUTFIX。用法：--dry | --apply"""
import sqlite3, csv, os, re, sys, time
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory = sqlite3.Row

TM = re.compile(r"题型\s*[一二三四五六七八九十]+")
# 安全名单：末句为故选/本题选/点评图/结论句，head 完整
SAFE = {"2176022", "2201126", "2201418", "2216529", "2217824", "2190977"}

cs = [x for x in csv.DictReader(open(os.path.join(EXP, "outside_rescue_plan_20261217_1705.csv"), encoding="utf-8-sig"))]
plan = []
for r in cs:
    if r["qid"] not in SAFE: continue
    d = con.execute("SELECT id,resource_id,analysis,pickable FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d:
        print("  不存在", r["qid"]); continue
    if d["pickable"] != 0:
        print("  非池外", r["qid"]); continue
    a = d["analysis"] or ""
    m = TM.search(a)
    if not m:
        print("  无题型标记", r["qid"]); continue
    head = a[:m.start()].strip()
    if len(head) < 15 or TM.search(head):
        print("  前段不达标", r["qid"]); continue
    plan.append((d["id"], d["resource_id"], a, head))

print("可清尾", len(plan))
for qid, rid, old, new in plan:
    print(f"  {qid} 前段{len(new)} 去尾{len(old)-len(new)}: ...{new[-30:]!r}")

if not APPLY:
    print("\nDRY 未写库"); con.close(); sys.exit(0)

con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
now = time.strftime("%Y-%m-%d %H:%M:%S")
n = 0
for qid, rid, old, new in plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)", (qid, rid, "mixed_tail", "analysis", old, now))
    con.execute("UPDATE questions SET analysis=? WHERE id=?", (new, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, rid, "OUTFIX", "mixed_tail",
                                              "截断解析尾部串入的下一题", 2, now))
    n += 1
con.commit()
print("已清尾", n)
# 复核残留
left = 0
for qid, rid, _, _ in plan:
    d = con.execute("SELECT analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if TM.search(d["analysis"] or ""): left += 1
print("清尾后解析残留题型串题", left)
con.close()
