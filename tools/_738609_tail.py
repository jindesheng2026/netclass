# -*- coding: utf-8 -*-
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit, parser
from collections import Counter
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
lines, imgs = textkit.extract_text_lines(p, md, "p_probe6", subsup=True)
ls = parser.clean_lines(lines)
# 定位「冲刺・终极预测练」
start = None
for i, x in enumerate(ls):
    if '冲刺' in x and '预测' in x:
        start = i; break
print("起算行:", start, "|", ls[start] if start else None, "| 总行", len(ls))
tail = ls[start:]
qs = parser.parse_lines(tail, unit_hint="", subject="化学")
n_ans = sum(1 for q in qs if q.get('has_answer'))
print("尾段出题:", len(qs), "| 有答案:", n_ans, "| %.0f%%" % (100.0*n_ans/max(1,len(qs))))
print("题型:", dict(Counter(q['qtype'] for q in qs)))
print("无答案的条目:")
for q in qs:
    if not q.get('has_answer'):
        print(f"  #{q['seq']} {q['qtype']} | {(q['stem'] or '')[:70]}")
print("\n答案质量抽查（第1、20、40、60题）:")
for idx in (0, 19, 39, 59):
    if idx < len(qs):
        q = qs[idx]
        print(f"\n#{q['seq']} {q['qtype']} ans={q.get('has_answer')}")
        print("   stem:", (q['stem'] or '')[:110].replace("\n"," "))
        print("   ans :", (q['answer'] or '')[:80].replace("\n"," "))
