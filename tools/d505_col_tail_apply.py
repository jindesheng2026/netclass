# -*- coding: utf-8 -*-
"""D505 栏目/章节标题尾行截尾：在池 33 条题干末行粘连"易错解答之——xxx/压轴题型X xxx"，剥离末行标题，保留正文与配图 IMG。
修复不改答案/解析/关联；备份 _outside_fix_bak，q_review_log 记 OUTFIX。用法：--dry | --apply"""
import sqlite3, csv, os, re, sys, time, datetime
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export"); DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
LIST = sorted(__import__("glob").glob(os.path.join(EXP, "d505_col_tail_list_*.csv")))[-1]
IMG = re.compile(r"【IMG:[^】]+】"); FLAT = re.compile(r"\s")
COL = re.compile(r"(易错解答之[—–\-—]+|^\s*[七八九十]+、?\s*压轴题型|^\s*压轴题型[一二三四五六七八九十]+\s|压轴题型$|专题题型$)")
BAD_END = re.compile(r"[？?。．.；;：:，,）)]")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.row_factory = sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
rows = list(csv.DictReader(open(LIST, encoding="utf-8-sig")))

plan, drop = [], []
for r in rows:
    qid = int(r["qid"])
    d = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not d: drop.append((qid, "不存在")); continue
    lines = [ln for ln in (d["stem"] or "").split("\n") if ln.strip()]
    if len(lines) < 2: drop.append((qid, "仅一行")); continue
    last = lines[-1].strip()
    if not (COL.search(last) and not BAD_END.search(last) and len(last) < 24):
        drop.append((qid, "末行不符")); continue
    new_stem = "\n".join(lines[:-1]); plain = IMG.sub("", new_stem)
    if len(FLAT.sub("", plain)) < 12 or not re.search(r"[一-鿿A-Za-z0-9]", plain):
        drop.append((qid, "截后碎片")); continue
    plan.append((d["id"], d["resource_id"], d["stem"], new_stem, last))

print("清单", os.path.basename(LIST), "可修", len(plan), "剔除", len(drop))
for x in drop: print("  drop", x)

if not APPLY:
    for qid, rid, old, new, last in plan[:5]:
        print(f"  {qid} 剥离[{last}]")
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
n = 0
for qid, rid, old, new, last in plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                (qid, rid, "col_tail", "stem", old, now))
    con.execute("UPDATE questions SET stem=? WHERE id=?", (new, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (qid, rid, "OUTFIX", "col_tail", "截去题干末行粘连的栏目/章节标题 " + last, 2, now))
    n += 1
con.commit()
print("已截尾修复", n)
# 复核残留
left = 0
for qid, *_ in plan:
    s = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
    if COL.search([ln.strip() for ln in s.split("\n") if ln.strip()][-1] or ""): left += 1
print("残留标题尾行", left)
con.close()
