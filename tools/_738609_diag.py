# -*- coding: utf-8 -*-
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit, parser
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
lines, imgs = textkit.extract_text_lines(p, md, "p_probe2", subsup=True)
ls = parser.clean_lines(lines)
print("clean 后行数:", len(ls))
st = parser.detect_answer_start(ls)
print("detect_answer_start ->", st, "（None 表示判定没有独立答案区）")
if st:
    print("  该位置上下文:", [x[:60] for x in ls[max(0,st-2):st+3]])
# 题号统计
numrows = [i for i,x in enumerate(ls) if re.match(r"^\s*\d{1,3}\s*[．.]", x)]
print("题号行:", len(numrows), "| 首个", numrows[:5])
# 直接跑 parse_lines
qs = parser.parse_lines(ls, unit_hint="", subject="化学")
print("\nparse_lines 出题:", len(qs), "| 有答案:", sum(1 for q in qs if q.get('has_answer')))
for q in qs[:12]:
    print(f"\n#{q['seq']} {q['qtype']} ans={q.get('has_answer')} opts={len(q['options'])}")
    print("   stem:", (q['stem'] or '')[:90].replace("\n"," "))
    print("   ans :", (q['answer'] or '')[:70].replace("\n"," "))
