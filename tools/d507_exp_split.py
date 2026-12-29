# -*- coding: utf-8 -*-
"""细分指数平铺命中：大写编号 / 单位 / 小写幂次。只读 dry。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

MS = qa._MS_POW
SCR = qa._MS_SCR
# 单位 token：字母后数字 + 紧跟单位词，或本身是面积/体积单位
UNIT_TAIL = re.compile(r"(m3|m2|cm3|cm2|dm3|dm2|km2|km3|s2|m/s2|kg|g|t|N|Pa|J|W|V|A|Ω|Hz|mL|L|ha|度|厘米|米|千克|克|平方米|立方米|吨|人|辆|件|天|元|次|分|秒|小时|分钟|km|m|cm|dm|mm|mg|kPa|kW|kW·h|度电)")
UP = re.compile(r"^[A-Z]")  # 大写编号 A1 R1 V1 F1

cls = collections.Counter()
pow_rows = []
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    fields = [qd["stem"] or "", qd["options"] or "", qd["answer"] or "", qd["analysis"] or ""]
    blob = " ".join(fields)
    if any(c in SCR for c in blob) or "^" in blob: continue
    # 找所有 字母+数字 token
    toks = MS.findall(blob)
    up_tok = [t for t in toks if UP.match(t)]
    low_tok = [t for t in toks if not UP.match(t)]
    # 单位上下文：低字母 token 后是否紧跟单位
    unit = 0
    for m in MS.finditer(blob):
        if UP.match(m.group()): continue
        tail = blob[m.end():m.end()+6]
        if UNIT_TAIL.match(tail): unit += 1
    low_pow = len(low_tok) - unit
    if up_tok: cls["含大写编号"] += 1
    if unit: cls["含单位"] += 1
    if low_pow >= 1:
        cls["含小写幂次候选"] += 1
        if len(pow_rows) < 40:
            pow_rows.append((r["id"], r["qtype"], blob[:75].replace("\n", " "), low_pow))
    n += 1

print("扫描", n)
for k, v in cls.items(): print(f"  {k:14s} {v}")
print("--- 小写幂次候选样例 ---")
for x in pow_rows[:30]: print("  ", x[0], x[1], "pow", x[3], "|", x[2])
con.close()
