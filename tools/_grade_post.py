# -*- coding: utf-8 -*-
"""年级回填后复核：按备份逐条 + 重扫小学/初中互串 + 页面筛选"""
import os, re, sys, json, glob, sqlite3, collections
os.chdir(r"E:\jin\netclass")
p = sorted(glob.glob(r"data\backup\年级回填_*.json"))[-1]
bk = json.load(open(p, encoding="utf-8"))
print("备份", os.path.basename(p), len(bk))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
bad = 0
for x in bk:
    r = c.execute("SELECT stage, grade FROM resources WHERE id=?", (x["rid"],)).fetchone()
    if not r or r["grade"] != x["new_grade"] or r["stage"] != x["new_stage"]:
        bad += 1
print("不一致", bad, "/", len(bk))

# 重扫：路径/卷名说小学、grade 说初中（或反之）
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
left = []
for r in c.execute("SELECT id, name, path, grade, question_count FROM resources WHERE question_count>0"):
    ng, pg = g_of(r["name"]), g_of(r["path"])
    real = ng if (ng and ng == pg) else (pg or ng)
    if real and r["grade"] and real != r["grade"]:
        left.append((r["id"], r["grade"], real, r["name"][:50]))
print("仍不一致", len(left))
for x in left[:8]:
    print("  ", x)

print("\ngrade 分布（改后，按题数）:")
for r in c.execute("SELECT grade, COUNT(*) n, SUM(question_count) q FROM resources GROUP BY grade ORDER BY q DESC"):
    print("  %-8s 卷%-7s 题%s" % (r["grade"], r["n"], r["q"]))
