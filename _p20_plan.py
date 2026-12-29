# -*- coding: utf-8 -*-
import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
clean = json.load(open(r"E:\jin\netclass\data\_p11_clean.json", encoding="utf-8"))
broken = json.load(open(r"E:\jin\netclass\data\_p11_broken.json", encoding="utf-8"))
SEG = ["ì", "í", "î", "ï", "{", "｛", "\uf0ec", "\uf0ef"]
def tail_cut(d):
    idx = [d.find(k) for k in SEG if k in d]
    if not idx: return d, None
    i = min(idx)
    return d[:i].rstrip(" ，,、−-"), d[i:]
def clean_ok(new):
    if len(new) < 3: return False
    if re.findall(r"[\u4e00-\u9fff]", new): return False
    # 不残留孤立数字堆：尾部连续 ≥2 个单数字 token
    toks = re.findall(r"\d+", new)
    if len(toks) >= 3: return False
    return True
trim, bad = [], []
for x in clean:
    qid, rid, ans, lens, arr, stem = x
    d_new, tail = tail_cut(arr[3])
    gr = cur.execute("SELECT r.grade FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?", (qid,)).fetchone()
    grade = gr[0] if gr else "?"
    if tail and clean_ok(d_new) and grade in ("七年级","八年级","九年级","小学","四年级","五年级","六年级","初一","初二","初三"):
        trim.append((qid, rid, ans, arr[3], d_new, grade))
    else:
        bad.append((qid, rid, ans, arr, grade))
for x in broken:
    bad.append((x[0], x[1], x[2], x[4], "?"))
print("截尾:", len(trim), " 标坏:", len(bad))
for x in trim:
    print("TRIM", x[0], x[5], "ans", repr(x[2]), "| NEW", repr(x[4]))
json.dump([[a,b,c,d,e,f] for a,b,c,d,e,f in trim],
          open(r"E:\jin\netclass\data\_p20_trim.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([[a,b,c,d,e] for a,b,c,d,e in bad],
          open(r"E:\jin\netclass\data\_p20_bad.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
