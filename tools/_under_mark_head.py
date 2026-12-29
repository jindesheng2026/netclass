# -*- coding: utf-8 -*-
"""用已抽好的 head 复核 167 卷开头形态"""
import json
d = json.load(open(r"E:\jin\netclass\data\export\欠切_answerfile复核.json", encoding="utf-8"))
EXCL = {13992, 20004, 20132}
t = json.load(open(r"E:\jin\netclass\data\export\欠切_answerfile分型.json", encoding="utf-8"))
ids = set(x["rid"] for x in t["A"] + t["B"]) | set(x["rid"] for x in t["C"] if x["rid"] not in EXCL)
ANSHEAD = ("答案", "参考", "评分", "解析", "题号", "一．选择", "一.选择", "一、选择", "二、填空", "解：")
odd = []
for x in d:
    if x["rid"] not in ids:
        continue
    h = (x["head"] or "").replace(" ", "")
    if not any(h.startswith(k) or k in h[:25] for k in ANSHEAD):
        odd.append(x)
print("167 卷中开头不像答案页的:", len(odd))
for x in odd:
    print("  %-7s %-46s | %s" % (x["rid"], (x["name"] or "")[:46], (x["head"] or "")[:60]))
