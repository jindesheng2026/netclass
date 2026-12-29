# -*- coding: utf-8 -*-
"""对 170 卷按名字分型：纯答案文件 / 试卷含答案 / 无答案词"""
import json, re
out = json.load(open(r"E:\jin\netclass\data\export\欠切_answerfile复核.json", encoding="utf-8"))
PURE = ("答案", "参考答案", "解析", "全解", "详解")
PAPERWORD = ("试卷", "试题", "测试卷", "检测", "练习", "月考", "期中", "期末", "模", "卷)")
A, B, C = [], [], []
for x in out:
    n = (x["name"] or "")
    has_ans = any(k in n for k in PURE)
    has_paper = any(k in n for k in ("试卷", "试题", "答题", "检测", "练习", "月考", "期中", "期末", "模")) or re.search(r"[一二三四五六七八九]?年级", n)
    if has_ans and not has_paper:
        A.append(x)
    elif has_ans and has_paper:
        B.append(x)
    else:
        C.append(x)
print("A 纯答案(名字无试卷词) %d | B 名字既有答案又有试卷词 %d | C 名字无答案词 %d" % (len(A), len(B), len(C)))
print("\n== A 样例")
for x in A[:12]:
    print("  %-7s %s" % (x["rid"], (x["name"] or "")[:56]))
print("\n== B 样例")
for x in B[:12]:
    print("  %-7s %s" % (x["rid"], (x["name"] or "")[:56]))
print("\n== C 全量")
for x in C:
    print("  %-7s %s" % (x["rid"], (x["name"] or "")[:56]))
json.dump({"A": A, "B": B, "C": C}, open(r"E:\jin\netclass\data\export\欠切_answerfile分型.json", "w",
          encoding="utf-8"), ensure_ascii=False, indent=1)
