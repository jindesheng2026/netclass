import csv, re, sys
sys.stdout.reconfigure(encoding="utf-8")
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\高疑卷42_20261206.csv",encoding="utf-8-sig")))
def cls(n):
    if re.search(r"答案", n): return "答案/解析卷"
    if re.search(r"知识点|公式|顺口溜|知识清单|考点清单|复习汇总|汇编|讲义|微专题|八大题型|十一大题型|数论巧解|数轴动点", n): return "知识点/讲义类"
    if re.search(r"小超市|口算", n): return "口算卡类"
    return "真试卷但抽取差"
from collections import defaultdict
g=defaultdict(lambda:[0,0])
for r in rows:
    k=cls(r["文件名"]); g[k][0]+=1; g[k][1]+=int(r["题数"])
for k,(c,q) in g.items(): print("%s: %d 卷 / %d 题" % (k,c,q))
print()
for r in rows:
    if cls(r["文件名"])=="真试卷但抽取差":
        print("  %s %s题 %s | %s" % (r["卷号"], r["题数"], r["文件名"][:46], r["示例题干"][:60]))
