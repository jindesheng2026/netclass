# -*- coding: utf-8 -*-
"""剩余 128 卷分类：是「路径归档错」还是「grade 错」"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
G = re.compile(r"(初|高)?([一二三四五六七八九])年级")
CN = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9}
PRI = {1:"一年级",2:"二年级",3:"三年级",4:"四年级",5:"五年级",6:"六年级"}
JUN = {1:"七年级",2:"八年级",3:"九年级"}
SEN = {1:"高一",2:"高二",3:"高三"}
def g_of(s):
    if not s: return None
    for m in G.finditer(s):
        pre, cn = m.group(1), CN[m.group(2)]
        if pre == "初": return JUN.get(cn)
        if pre == "高": return SEN.get(cn)
        if cn <= 6: return PRI[cn]
    return None

cat = collections.Counter(); rows = []
for r in c.execute("SELECT id, name, path, grade, question_count, subject FROM resources WHERE question_count>0"):
    ng, pg = g_of(r["name"]), g_of(r["path"])
    real = ng if (ng and ng == pg) else (pg or ng)
    if not real or not r["grade"] or real == r["grade"]:
        continue
    if ng and ng == r["grade"]:
        cat["路径归档错(grade与卷名一致)"] += 1
    elif pg and pg == r["grade"]:
        cat["卷名错(grade与路径一致)"] += 1
    else:
        cat["都不一致"] += 1
    rows.append({"rid": r["id"], "grade": r["grade"], "path_g": pg, "name_g": ng, "name": r["name"], "path": r["path"]})
print(dict(cat), "共", len(rows))
print("\n路径归档错（高中/初中卷放在小学目录）：")
for x in [y for y in rows if y["name_g"] == y["grade"]][:10]:
    print("  [%s] grade=%s 路径=%s | %s" % (x["rid"], x["grade"], x["path_g"], x["name"][:50]))
json.dump(rows, open(r"data\_grade_left.json", "w", encoding="utf-8"), ensure_ascii=False)
