# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
os.makedirs(md, exist_ok=True)
lines, imgs = textkit.extract_text_lines(p, md, "p_probe", subsup=True)
print("行数:", len(lines), "| 图:", len(imgs), "| 总字:", sum(len(x) for x in lines))
ls = sorted(len(x) for x in lines)
print("行长分位: 中位", ls[len(ls)//2], "| 90%", ls[int(len(ls)*0.9)], "| 最大", ls[-1])
print("\n前 6 行:")
for i, x in enumerate(lines[:6]):
    print(f"[{i}] len={len(x)} {x[:200]}")
print("\n含【答案】的行数:", sum(1 for x in lines if "【答案】" in x))
print("含【详解】的行数:", sum(1 for x in lines if "【详解】" in x))
import re
print("题号行数(行首 数字．):", sum(1 for x in lines if re.match(r"^\s*\d{1,3}\s*[．.]", x)))
