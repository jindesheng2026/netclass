# -*- coding: utf-8 -*-
import sqlite3, json, re, datetime
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
TRIM = [1873613, 1879537, 2203151, 2207705, 1875820]
SEG = ["ì", "í", "î", "ï", "{", "｛", "\uf0ec", "\uf0ef"]
def cut_opt(d):
    idx = [d.find(k) for k in SEG if k in d]
    if not idx: return d, None
    i = min(idx)
    return d[:i].rstrip(" ，,、−-"), d[i:]
def cut_analysis(a):
    if not a: return a, None
    m = re.search(r"故选[：:]\s*[A-DＡ-Ｄ]", a)
    if not m: return a, None
    keep = a[:m.end()].rstrip("．. ")
    tail = a[m.end():]
    if tail.strip():
        return keep + "．", tail
    return a, None
for qid in TRIM:
    r = cur.execute("SELECT options,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    arr = json.loads(r[0])
    d_new, tail = cut_opt(arr[3])
    arr[3] = d_new
    a_new, atail = cut_analysis(r[1])
    print("="*24, qid)
    print(" OPT OLD:", repr(r[0]))
    print(" OPT NEW:", repr(json.dumps(arr, ensure_ascii=False)))
    print(" ANA OLD:", repr((r[1] or "")[-120:]))
    print(" ANA NEW:", repr((a_new or "")[-120:]) if a_new != r[1] else "  不变")
