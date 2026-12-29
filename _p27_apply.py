# -*- coding: utf-8 -*-
import sqlite3, json, re, datetime, sys

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB, timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _p07_bak(
    id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts = datetime.datetime.now().isoformat(timespec="seconds")

SEG = ["ì", "í", "î", "ï", "{", "｛", "\uf0ec", "\uf0ef"]
TRIM = [1873613, 1879537, 2203151, 2207705, 1875820]
BAD = json.load(open(r"E:\jin\netclass\data\_p24_bad.json", encoding="utf-8"))
REASON = "选项残文互串/结构损坏，无法自动复原（D449）"

def cut_opt(d):
    idx = [d.find(k) for k in SEG if k in d]
    if not idx: return d
    i = min(idx)
    return d[:i].rstrip(" ，,、−-")

def cut_analysis(a):
    if not a: return a, False
    m = re.search(r"故选[：:]?\s*[A-DＡ-Ｄ][．.。]?", a)
    if not m: return a, False
    keep = a[:m.end()].rstrip("．.。 ")
    tail = a[m.end():]
    if not tail.strip(): return a, False
    return keep + "．", True

# ---- 1) 截尾 5 条 ----
n_opt = n_ana = 0
for qid in TRIM:
    r = cur.execute("SELECT options, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    old_opt, old_ana = r[0], r[1]
    arr = json.loads(old_opt)
    arr[3] = cut_opt(arr[3])
    new_opt = json.dumps(arr, ensure_ascii=False)
    new_ana, changed = cut_analysis(old_ana)
    cur.execute("INSERT INTO _p07_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                (qid, "options", old_opt, new_opt, ts))
    cur.execute("UPDATE questions SET options=? WHERE id=?", (new_opt, qid))
    n_opt += 1
    if changed:
        cur.execute("INSERT INTO _p07_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                    (qid, "analysis", old_ana, new_ana, ts))
        cur.execute("UPDATE questions SET analysis=? WHERE id=?", (new_ana, qid))
        n_ana += 1
    print("TRIM", qid, "->", arr[3], "| ana_changed", changed)

# ---- 2) 标坏 589 ----
for qid in BAD:
    r = cur.execute("SELECT opts_bad, txt_reason FROM questions WHERE id=?", (qid,)).fetchone()
    old_ob, old_re = r[0] or 0, r[1] or ""
    cur.execute("INSERT INTO _p07_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                (qid, "opts_bad", str(old_ob), "1", ts))
    cur.execute("INSERT INTO _p07_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                (qid, "txt_reason", old_re, REASON, ts))
    cur.execute("UPDATE questions SET opts_bad=1, txt_reason=? WHERE id=?", (REASON, qid))
c.commit()
print("options trimmed:", n_opt, " analysis trimmed:", n_ana, " bad marked:", len(BAD))

# 复核
print("opts_bad total:", cur.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
print("pool pickable:", cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("bak rows:", cur.execute("SELECT COUNT(*) FROM _p07_bak").fetchone()[0])
c.close()
