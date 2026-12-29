# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit, parser
from collections import Counter
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
lines, imgs = textkit.extract_text_lines(p, md, "p_probe8", subsup=True)
ls = parser.clean_lines(lines)
cuts = [(3939,4140,'选择题20'), (4140,4320,'坐标图像15'), (4320,4654,'工艺流程20'),
        (4654,4862,'填空10'), (4862,5189,'实验探究10'), (5189,5357,'计算10')]
allq = []; report = []
for a,b,tag in cuts:
    qs = parser.parse_lines(ls[a:b], unit_hint="", subject="化学")
    n = len(qs); na = sum(1 for q in qs if q.get('has_answer'))
    report.append((tag, n, na))
    print(f"{tag:<10} 行{a}-{b} 出题 {n:>2} 有答案 {na:>2} | 题型 {dict(Counter(q['qtype'] for q in qs))}")
    allq += qs
print("\n合计", len(allq), "有答案", sum(1 for q in allq if q.get('has_answer')))
print("\n各块末题检查（是否吃进下一块）:")
for a,b,tag in cuts:
    qs = parser.parse_lines(ls[a:b], unit_hint="", subject="化学")
    if qs:
        print(f"  {tag}: 末题 #{(qs[-1]['stem'] or '')[:60]}")
print("\n工艺流程块逐题（20 题应齐）:")
qs = parser.parse_lines(ls[4320:4654], unit_hint="", subject="化学")
for q in qs:
    print(f"  #{q['seq']:>2} {q['qtype']:<6} ans={q.get('has_answer')} 选项{len(q['options'])} | {(q['stem'] or '')[:56]}")
