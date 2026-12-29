# -*- coding: utf-8 -*-
"""收紧版指数平铺候选：排除大写编号/单位/数列下标/纯数字。只读 dry。
输出收紧后题数、字段分布、样例与误报抽查。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

MS = qa._MS_POW
SCR = qa._MS_SCR
UP = re.compile(r"^[A-Z]")
# 单位尾：token 后紧跟面积/体积/速度/质量等单位
UNIT_TAIL = re.compile(
    r"(m3|m2|cm3|cm2|dm3|dm2|km2|km3|s2|m/s2|kg|mg|g|t|N|Pa|kPa|J|W|kW|V|A|Ω|Hz|mL|L|ha|"
    r"度|厘米|米|千克|克|平方米|立方米|吨|人|辆|件|天|元|次|分|秒|小时|分钟|km|m|cm|dm|mm|kW·h|度电|cm/s|m/s)")
# 数列下标：字母+n（Sn/an/bn/xn/yn/dn/qn/kn/hn）
SEQ = re.compile(r"^[a-z]n$")
DIGIT_BEFORE = re.compile(r"[0-9.\%]")

def pow_tokens(blob):
    out = []
    for m in MS.finditer(blob):
        t = m.group()
        if UP.match(t): continue
        if SEQ.match(t): continue
        tail = blob[m.end():m.end()+6]
        if UNIT_TAIL.match(tail): continue
        prev = blob[m.start()-1] if m.start() > 0 else ""
        if DIGIT_BEFORE.match(prev): continue
        out.append(t)
    return out

cnt = collections.Counter()
samples = []
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    fields = [qd["stem"] or "", qd["options"] or "", qd["answer"] or "", qd["analysis"] or ""]
    blob = " ".join(fields)
    if any(c in SCR for c in blob) or "^" in blob: continue
    pt = pow_tokens(blob)
    if pt:
        cnt["题数"] += 1
        if len(samples) < 40:
            samples.append((r["id"], r["qtype"], qd["_subject"], blob[:72].replace("\n", " "), len(pt)))
    n += 1

print("扫描", n, "| 收紧后候选", cnt["题数"])
for x in samples[:30]:
    print("  ", x[0], x[1], x[2], "pow", x[4], "|", x[3])
con.close()
