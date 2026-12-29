# -*- coding: utf-8 -*-
"""d507 指数/幂次上标平铺全库扫描（只读 dry）。
统计 变量紧跟数字 形态在 stem/options/answer/analysis 各字段命中量与样例，
区分数理化语境与单位/坐标/乘法。复用 qa._MS_POW。"""
import sqlite3, sys, os, re, collections, csv, random
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

MS = qa._MS_POW
SCR = qa._MS_SCR
# 单位/坐标/题号等误报线索
UNIT = re.compile(r"(m3|cm3|dm3|m2|cm2|dm2|km2|ha|m³|cm³|度|千克|克|米|厘米|平方米|立方米|ml|L|吨|人|辆|件|天|元|元/|次|分|秒|小时|分钟)")

stats = collections.Counter()
by_field = collections.Counter()
samples = {"stem": [], "options": [], "answer": [], "analysis": []}
subj_hit = collections.Counter()
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    subj = qd["_subject"]
    fields = {"stem": qd["stem"] or "", "options": qd["options"] or "",
              "answer": qd["answer"] or "", "analysis": qd["analysis"] or ""}
    hit_fields = []
    for f, txt in fields.items():
        if not txt: continue
        if any(c in SCR for c in txt): continue  # 已有上标字符，不算平铺
        if "^" in txt or "^{" in txt: continue
        h = MS.findall(txt)
        if h:
            hit_fields.append(f); by_field[f] += len(h)
    if hit_fields:
        stats["题数"] += 1
        subj_hit[subj] += 1
        for f in hit_fields:
            if len(samples[f]) < 25:
                samples[f].append((r["id"], r["qtype"], fields[f][:70].replace("\n", " ")))
    n += 1

print("扫描题数", n)
print("命中平铺题数", stats["题数"])
print("各字段命中次数", dict(by_field))
print("--- 学科分布(前15) ---")
for k, v in subj_hit.most_common(15): print(f"  {k or '(空)':14s} {v}")
for f in samples:
    print("="*14, f, "样例", len(samples[f]))
    for x in samples[f][:12]: print("  ", x[0], x[1], "|", x[2])

OUT = r"E:\jin\netclass\data\export"
con.close()
