# -*- coding: utf-8 -*-
"""D505 复判 dry：选项尾页脚残文截尾（14 条）。
选项末项尾部混入「页 / 页 七下 / 页 八下」等教材页脚，剥离；截后每项非空、项数不变。
备份 _outside_fix_bak，q_review_log 记 OUTFIX。用法：--dry | --apply"""
import sqlite3, csv, os, re, sys, time, json, glob

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export"); DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
FOOT = re.compile(u"[ \t]*页\s*[七八九]?[上下]?\s*$")
FLAT = re.compile(r"\s")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory = sqlite3.Row

LEDGER = sorted(glob.glob(os.path.join(EXP, "d505_rejudge_reclass_*.csv")))[-1]
rows = list(csv.DictReader(open(LEDGER, encoding="utf-8-sig")))
plan = []; drop = []
ALNUM = re.compile(r"[一-鿿A-Za-z0-9]|【IMG:")
for r in rows:
    qid = int(r["qid"])
    d = con.execute("SELECT id,resource_id,options FROM questions WHERE id=?", (qid,)).fetchone()
    if not d: drop.append((qid, "不存在")); continue
    try: opts = [o for o in json.loads(d["options"] or "[]") if isinstance(o, str)]
    except Exception: opts = []
    if not opts: drop.append((qid, "无选项")); continue
    # 仅尾部含「页」字页脚的项才替换；其余原样保留
    new = [FOOT.sub("", o).rstrip() if FOOT.search(o) else o for o in opts]
    if new == opts: drop.append((qid, "尾脚已不符")); continue
    if any(not x.strip() for x in new): drop.append((qid, "截后空项")); continue
    plan.append((d["id"], d["resource_id"], d["options"], json.dumps(new, ensure_ascii=False)))

print("可修", len(plan), "剔除", len(drop))
import collections as _c
print("剔除原因", dict(_c.Counter(x[1] for x in drop)))
for x in drop[:5]: print("  drop", x)

if not APPLY:
    for qid, rid, old, new in plan[:6]:
        print(f"  {qid}: {json.loads(old)} -> {json.loads(new)}")
    print("DRY（未写库）"); con.close(); sys.exit(0)

con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
now = time.strftime("%Y-%m-%d %H:%M:%S")
for qid, rid, old, new in plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                (qid, rid, "opt_tail", "options", old, now))
    con.execute("UPDATE questions SET options=? WHERE id=?", (new, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (qid, rid, "OUTFIX", "opt_tail", "截去选项尾部教材页脚残文", 2, now))
con.commit()
print("已截尾修复", len(plan))
# 复核残留页脚
left = 0
for qid, *_ in plan:
    o = con.execute("SELECT options FROM questions WHERE id=?", (qid,)).fetchone()
    if any(FOOT.search(x.strip()) for x in json.loads(o["options"] or "[]")): left += 1
print("残留页脚", left)
con.close()
