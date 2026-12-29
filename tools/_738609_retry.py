# -*- coding: utf-8 -*-
import sys, os, re, importlib
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit, parser
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
lines, imgs = textkit.extract_text_lines(p, md, "p_probe4", subsup=True)
ls = parser.clean_lines(lines)
print("detect_answer_start ->", parser.detect_answer_start(ls))
qs = parser.parse_lines(ls, unit_hint="", subject="化学")
n_ans = sum(1 for q in qs if q.get('has_answer'))
print("出题:", len(qs), "| 有答案:", n_ans, "| 答案率 %.0f%%" % (100.0*n_ans/max(1,len(qs))))
from collections import Counter
print("题型:", dict(Counter(q['qtype'] for q in qs)))
print("\n前 8 题:")
for q in qs[:8]:
    print(f"\n#{q['seq']} {q['qtype']} ans={q.get('has_answer')} 选项{len(q['options'])}")
    print("   stem:", (q['stem'] or '')[:100].replace("\n"," "))
    print("   ans :", (q['answer'] or '')[:80].replace("\n"," "))
print("\n尾部 5 题:")
for q in qs[-5:]:
    print(f"#{q['seq']} {q['qtype']} ans={q.get('has_answer')} | {(q['stem'] or '')[:70]}")
