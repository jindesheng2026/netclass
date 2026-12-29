# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import textkit, parser
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\F1457-2026《中考考前最后一课》全科\2026《中考考前最后一课》化学(解析版).docx"
md = r"E:\jin\netclass\data\media\_probe738609"
lines, imgs = textkit.extract_text_lines(p, md, "p_probe7", subsup=True)
ls = parser.clean_lines(lines)
print("=== 小节标题行（尾段 3939 以后，短行含「题/练/预测/冲刺」）")
for i in range(3939, len(ls)):
    x = ls[i].strip()
    if 3 <= len(x) <= 22 and re.search(r'题|练|预测|冲刺|押题|专练', x) and not re.search(r'[，。；：]', x):
        print(f"  {i}| {x}")
print("\n=== 题号行分布（尾段）")
nums = [(i, int(re.match(r'^\s*(\d{1,3})', ls[i]).group(1))) for i in range(3939, len(ls)) if re.match(r'^\s*\d{1,3}\s*[．.]', ls[i])]
print("共", len(nums), "行；前后:", nums[:8], "...", nums[-8:])
# 看是否有多段从 1 重新开始
reset = [(i,n) for k,(i,n) in enumerate(nums) if n == 1]
print("编号回到 1 的位置:", reset)
print("\n=== 4415 附近（第二次被判答案区处）")
for i in range(4410, 4445):
    print(f"{i}| {ls[i][:100]}")
