# -*- coding: utf-8 -*-
"""比例分式塌陷 保守真坏子集扫描（只读 dry）。
真坏：题干无填空线，末行是纯代数碎片（无汉字/无整句句号），求式与已知条件断裂。
对照：题干完整句（含汉字/．结尾）不纳入；解析/答案残另案。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

HAN = re.compile(u"[一-龥]")
FRAG = re.compile(u"^[\\s𝑎-𝑧a-zA-Z𝑐𝑏𝑎0-9＋+−×÷·/()（）.．²³ⁿ-]+$")
VAR = re.compile(u"[𝑎-𝑧a-zA-Z𝑐]")
ANS_FRAG = re.compile(u"^[\\s0-9𝑎-𝑧a-zA-Z/．.（）()-]+$")

def ans_bad(ans):
    a = qa.IMG_RE.sub("", ans or "").strip()
    if not a: return True
    lines = [l.strip() for l in a.split(u"\n") if l.strip()]
    if len(lines) >= 2 and all(ANS_FRAG.match(l) and len(l) <= 4 for l in lines):
        return True
    return False

buck = collections.Counter(); rows = []
n = 0
for r in con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions"):
    subj = smap.get(r["resource_id"], "")
    if u"数学" not in subj:
        n += 1; continue
    stem, ans = r["stem"] or "", r["answer"] or ""
    if u"_" in stem or u"＿" in stem:
        n += 1; continue
    lines = [l.strip() for l in stem.split(u"\n") if l.strip()]
    if not lines:
        n += 1; continue
    last = lines[-1]
    # 末行纯代数碎片：无汉字、无整句句号、含变量
    if HAN.search(last) or u"．" in last or u"。" in last:
        n += 1; continue
    if FRAG.match(last) and VAR.search(last):
        tag = "FRAG_ANSBAD" if ans_bad(ans) else "FRAG"
        buck["在池" if r["pickable"] == 1 else "池外"] += 1
        buck[tag] += 1
        if len(rows) < 300:
            rows.append((r["id"], r["qtype"], r["pickable"], tag,
                         stem[:60].replace("\n", " "), ans[:18].replace("\n", "/")))
    n += 1

print("扫描", n, "| 末行碎片题", sum(buck.values()))
print(dict(buck))
for x in rows[:25]:
    print("  ", x[0], x[1], "pk", x[2], x[3], "|", x[4], "| ans:", x[5])
with open(os.path.join(ROOT, "data", "export", "d508_ratio_frag.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid", "qtype", "pickable", "tag", "stem", "ans"]); w.writerows(rows)
con.close()
