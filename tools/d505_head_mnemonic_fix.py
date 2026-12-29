# -*- coding: utf-8 -*-
"""D505 题干头部混入上题方法口诀/提示句：按题号切点截前缀。
安全闸：截后主体汉字≥8、题干主体在、有答案；不改选项/答案/解析。
备份 _outside_fix_bak，q_review_log OUTFIX。用法：--dry | --apply"""
import sqlite3, csv, os, re, sys, time

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
DB = os.path.join(ROOT, "data", "app.db"); APPLY = "--apply" in sys.argv
IDS = [1913636, 1913638, 1913640]
# 题号起点：形如 701． / 702． / 703．（全角点），题号前为口诀句
QNO = re.compile(r"\d{3}．")
HAN = re.compile(r"[一-鿿]")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

plan, drop = [], []
for q in IDS:
    d = con.execute("SELECT id,resource_id,stem,answer FROM questions WHERE id=?", (q,)).fetchone()
    if not d:
        drop.append((q, "不存在")); continue
    stem, ans = d[2] or "", (d[3] or "").strip()
    m = QNO.search(stem)
    if not m:
        drop.append((q, "无题号切点")); continue
    new = stem[m.start():].strip()
    plain = re.sub(r"【IMG[^】]*】", "", new)
    if len(HAN.findall(plain)) < 8 or not ans:
        drop.append((q, "截后主体不达标/无答案")); continue
    plan.append((d[0], d[1], stem, new))

print("可修", len(plan), "剔除", drop)
for q, rid, old, new in plan:
    print("="*14, q)
    print("  前:", old[:90])
    print("  后:", new[:90])

if not APPLY:
    print("\nDRY（未写库）"); con.close(); sys.exit(0)

now = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
for q, rid, old, new in plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                (q, rid, "stem_head_mnemonic", "stem", old, now))
    con.execute("UPDATE questions SET stem=? WHERE id=?", (new, q))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (q, rid, "OUTFIX", "stem_head_mnemonic",
                                              "截去题干头部串入的上题方法口诀", 2, now))
con.commit()
# 复核残留：截后不再含口诀前缀
left = 0
for q, rid, old, new in plan:
    cur = con.execute("SELECT stem FROM questions WHERE id=?", (q,)).fetchone()[0]
    if not QNO.search(cur) or cur != new: left += 1
print("已修", len(plan), "复核异常", left)
con.close()
