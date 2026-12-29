# -*- coding: utf-8 -*-
"""候选 95 份 → 判定表（审计用）"""
import sys, os, csv, re
sys.stdout.reconfigure(encoding="utf-8")
OUT = r"E:\jin\netclass\data\export"
rows = list(csv.reader(open(os.path.join(OUT, "跨科错配_候选_宽_20261206.csv"), encoding="utf-8-sig")))[1:]
CONF = {16724:"确认错标 数学→物理", 11671:"确认错标 数学→物理（副本）", 11722:"确认错标 数学→物理（副本）",
        29389:"确认错标 生物→物理", 1732:"确认错标 物理→化学（副本）", 1734:"确认错标 物理→化学（副本）",
        45598:"确认错标 数学→英语（副本）", 45685:"确认错标 语文→数学"}
MIX = re.compile(r"理综|文综|百科|竞赛|规划|须知|说明|目录|寒假|暑假")
seen = {}
for rid, name, own, osub, qn, o, ov, ev, grade, path in rows:
    k = (name, own)
    if k in seen: continue
    seen[k] = (int(rid), name, own, osub, int(qn), int(o), int(ov), ev, grade, path)
out = []
for rid, name, own, osub, qn, o, ov, ev, grade, path in seen.values():
    if rid in CONF: verdict = CONF[rid]
    elif MIX.search(name): verdict = "非试卷/合卷，单列"
    elif ov >= 0.5*max(qn,1) or o == 0: verdict = "误伤：跨学科实践/情境题"
    else: verdict = "误伤：本学科内容为主"
    out.append([rid, name, own, osub, qn, o, ov, "%.0f%%" % (100*ov/max(qn,1)), verdict, ev, grade, path])
out.sort(key=lambda x: (0 if x[8].startswith("确认") else 1, -int(x[6])))
with open(os.path.join(OUT, "跨科错配_候选与判定_20261206.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["资源id","卷名","标学科","疑似科","题数","本学科命中","他科命中","他科占比","判定","证据词","年级","路径"])
    for x in out: w.writerow(x)
import collections
print("判定表", len(out), "份")
for k, v in collections.Counter(x[8].split("（")[0] for x in out).most_common():
    print("  ", k, v)
