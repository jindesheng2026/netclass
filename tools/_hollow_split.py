# -*- coding: utf-8 -*-
"""把 1,319 个「空心公式」再分两类：
TV  真空心：等号后直接标点/句尾，附近没有孤行符号
FR  分式拆行：等号后几行内存在 ≤6 字符的孤行（x / k / 数字），页面上能拼回去
"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
hits = json.load(open(r"data\_txtbad_scan.json", encoding="utf-8"))
t = [h for h in hits if "空心公式" in (h.get("tags") or [])]
c = sqlite3.connect(r"data/app.db")
LONE = re.compile(r"^[\s0-9a-zA-Z\u2212+\-/.·]{1,6}$")
cat = collections.Counter(); out = {"TV": [], "FR": []}
for h in t:
    st = c.execute("SELECT stem FROM questions WHERE id=?", (h["id"],)).fetchone()[0] or ""
    lines = [x.strip() for x in st.split("\n")]
    has_lone = any(LONE.match(x) and x for x in lines)
    k = "FR" if has_lone else "TV"
    cat[k] += 1
    out[k].append(h["id"])
print(dict(cat), "| 合计", sum(cat.values()))
json.dump(out, open(r"data\_hollow_split.json", "w", encoding="utf-8"))
print("--- TV 样本（真空心）---")
for qid in out["TV"][:6]:
    st = c.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    print("q%d :: %s" % (qid, st[:120].replace("\n", " ⏎ ")))
print("--- FR 样本（拆行可读）---")
for qid in out["FR"][:6]:
    st = c.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    print("q%d :: %s" % (qid, st[:120].replace("\n", " ⏎ ")))
