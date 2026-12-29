# -*- coding: utf-8 -*-
"""全库：年级字段 vs 路径/卷名（正确处理「初三年级」「高一年级」前缀）"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
PRI = {1: "一年级", 2: "二年级", 3: "三年级", 4: "四年级", 5: "五年级", 6: "六年级"}
JUN = {1: "七年级", 2: "八年级", 3: "九年级"}
SEN = {1: "高一", 2: "高二", 3: "高三"}

# 初X年级 / 高X年级 / X年级
G = re.compile(r"(初|高)?([一二三四五六七八九])年级")

def to_grade(path, name):
    for src in (path or "", name or ""):
        for m in G.finditer(src):
            pre, cn = m.group(1), CN[m.group(2)]
            if pre == "初":
                return JUN.get(cn)
            if pre == "高":
                return SEN.get(cn)
            if cn <= 6:
                return PRI[cn]
    return None

def to_grade_stage(path):
    """路径里的 小学/初中/高中 目录"""
    m = re.search(r"[\\/](小学|初中|高中)[\\/]", path or "")
    return m.group(1) if m else None

bad, cases = collections.Counter(), []
empty = 0
for r in c.execute("SELECT id, name, path, grade, subject, question_count FROM resources WHERE question_count>0"):
    real = to_grade(r["path"], r["name"])
    g = (r["grade"] or "").strip()
    if not g:
        empty += 1
        continue
    if not real:
        continue
    if real != g:
        bad[(g, real)] += 1
        cases.append({"rid": r["id"], "name": r["name"], "path": r["path"], "grade": g, "real": real})
print("空 grade 卷:", empty)
print("年级字段与路径/卷名不一致:", len(cases), "卷")
for (g, real), n in bad.most_common(15):
    print("  grade=%-6s 实为 %-6s → %d 卷" % (g, real, n))
json.dump(cases, open(r"data\_grade_bad.json", "w", encoding="utf-8"), ensure_ascii=False)
print("落盘", len(cases))
for x in cases[:6]:
    print("\n[%s] grade=%s 实=%s\n  %s\n  %s" % (x["rid"], x["grade"], x["real"], x["name"][:56], x["path"][:90]))
