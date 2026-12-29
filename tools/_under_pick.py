# -*- coding: utf-8 -*-
"""从 B 类随机抽 n 卷 rid"""
import json, random, sys
d = json.load(open(r"E:\jin\netclass\data\export\欠切_answerfile分型.json", encoding="utf-8"))
B = [x["rid"] for x in d["B"]]
A = [x["rid"] for x in d["A"]]
C = [x["rid"] for x in d["C"]]
random.seed(7)
print("B:", ",".join(str(x) for x in random.sample(B, min(14, len(B)))))
print("A:", ",".join(str(x) for x in random.sample(A, min(8, len(A)))))
print("C:", ",".join(str(x) for x in C))
