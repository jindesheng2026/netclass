# -*- coding: utf-8 -*-
"""三方比对：路径年级 / 卷名年级 / grade 字段"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
PRI = {1: "一年级", 2: "二年级", 3: "三年级", 4: "四年级", 5: "五年级", 6: "六年级"}
JUN = {1: "七年级", 2: "八年级", 3: "九年级"}
SEN = {1: "高一", 2: "高二", 3: "高三"}
G = re.compile(r"(初|高)?([一二三四五六七八九])年级")

def to_grade(s):
    if not s:
        return None
    for m in G.finditer(s):
        pre, cn = m.group(1), CN[m.group(2)]
        if pre == "初": return JUN.get(cn)
        if pre == "高": return SEN.get(cn)
        if cn <= 6: return PRI[cn]
    return None

cat = collections.Counter()
rows_agree, rows_conflict, rows_empty = [], [], []
for r in c.execute("SELECT id, name, path, grade, question_count FROM resources WHERE question_count>0"):
    pg = to_grade(r["path"])
    ng = to_grade(r["name"])
    g = (r["grade"] or "").strip()
    if pg and ng and pg == ng:
        if g and g != pg: rows_agree.append({"rid": r["id"], "grade": g, "real": pg, "name": r["name"]})
    elif pg or ng:
        real = ng or pg
        if g and g != real: rows_conflict.append({"rid": r["id"], "grade": g, "path_g": pg, "name_g": ng, "name": r["name"], "path": r["path"]})
    if not g and (pg or ng):
        rows_empty.append({"rid": r["id"], "real": ng or pg, "name": r["name"]})
print("A 路径与卷名同口但 grade 不同（改 grade 可高置信）:", len(rows_agree))
print("B 路径与卷名本身打架（需看内容）:", len(rows_conflict))
print("C grade 为空但可推断:", len(rows_empty))
print("\nA 按 grade→real:")
cc = collections.Counter((x["grade"], x["real"]) for x in rows_agree)
for k, n in cc.most_common(10): print("  %s → %s : %d" % (k[0], k[1], n))
print("\nB 样本:")
for x in rows_conflict[:6]:
    print("  [%s] grade=%s 路径=%s 卷名=%s\n    %s" % (x["rid"], x["grade"], x["path_g"], x["name_g"], x["name"][:70]))
json.dump({"agree": rows_agree, "conflict": rows_conflict, "empty": rows_empty},
          open(r"data\_grade_three.json", "w", encoding="utf-8"), ensure_ascii=False)
print("落盘 data\\_grade_three.json")
