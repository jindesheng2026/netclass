# -*- coding: utf-8 -*-
"""保留集 img_close 5 条解析段断头补闭合：完整扩展名 + media 落地才补。
备份 _outside_fix_bak，OUTFIX 留痕。用法：--dry | --apply"""
import sqlite3, csv, os, re, sys, time, json, glob

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
MEDIA = os.path.join(ROOT, "data", "media"); EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
IC = ["2203976", "2219983", "2227631", "2227653", "2239936"]

plan = []
for q in IC:
    d = con.execute("SELECT id,resource_id,stem,options,answer,analysis,images FROM questions WHERE id=?", (q,)).fetchone()
    if not d: continue
    qid, rid, st, op, an, al, img = d
    changed, backup = {}, {}
    for f in ("stem", "options", "answer", "analysis"):
        v = {"stem": st, "options": op, "answer": an, "analysis": al}[f]
        if not isinstance(v, str) or "【IMG:" not in v: continue
        def sub(mo):
            tok = mo.group(1)
            if not EXT.search(tok): return mo.group(0)
            if not os.path.exists(os.path.join(MEDIA, str(rid), tok)): return mo.group(0)
            return "【IMG:%s】" % tok
        nv = HEAD_OPEN.sub(sub, v)
        if nv != v:
            changed[f] = nv; backup[f] = v
    if changed:
        plan.append((qid, rid, backup, changed))
print("可补闭合", len(plan))
for qid, rid, backup, changed in plan:
    for f, nv in changed.items():
        print(f"  {qid} {f}: 旧{backup[f][:40]!r} -> 新{nv[:40]!r}")

if not APPLY:
    print("DRY"); con.close(); sys.exit(0)

now = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
n = 0
for qid, rid, backup, changed in plan:
    for f, nv in changed.items():
        con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)", (qid, rid, "img_close", f, backup[f], now))
        con.execute(f"UPDATE questions SET {f}=? WHERE id=?", (nv, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, rid, "OUTFIX", "img_close", "解析段断头图号补闭合", 2, now))
    n += 1
con.commit()
# 复核残留
left = 0
for qid, rid, _, _ in plan:
    d = con.execute("SELECT stem,options,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    for v in d[0:]:
        v = v or ""
        left += v.count("【IMG:") - len(re.findall(r"【IMG:[^】\n]{1,160}】", v))
print("已补闭合", n, " 残留断头", left)
con.close()
