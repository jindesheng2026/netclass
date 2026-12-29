# -*- coding: utf-8 -*-
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit, parser
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
lines, imgs = textkit.extract_text_lines(p, md, "p_probe5", subsup=True)
ls = parser.clean_lines(lines)
print("detect_answer_start ->", parser.detect_answer_start(ls))
qs = parser.parse_lines(ls, unit_hint="", subject="化学")
n_ans = sum(1 for q in qs if q.get('has_answer'))
print("出题:", len(qs), "| 有答案:", n_ans, "| 答案率 %.0f%%" % (100.0*n_ans/max(1,len(qs))))
from collections import Counter
print("题型:", dict(Counter(q['qtype'] for q in qs)))
print("无答案题前 6 条（看是不是讲义段）:")
k = 0
for q in qs:
    if not q.get('has_answer'):
        print(f"  #{q['seq']} {q['qtype']} | {(q['stem'] or '')[:60]}")
        k += 1
        if k >= 6: break
print("\n有答案题抽样：")
k = 0
for q in qs:
    if q.get('has_answer'):
        print(f"\n#{q['seq']} {q['qtype']} 选项{len(q['options'])}")
        print("   stem:", (q['stem'] or '')[:100].replace("\n"," "))
        print("   ans :", (q['answer'] or '')[:90].replace("\n"," "))
        k += 1
        if k >= 6: break
