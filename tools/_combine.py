import sqlite3, csv, sys, json
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
fw=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_fw_badop_20261206.csv",encoding="utf-8-sig")))
from collections import Counter
print("全角缺项 263 判据分布:", Counter(r["判据"] for r in fw))
print("  来源分布:", Counter(r["来源"] for r in fw))
print("\n选项只剩运算符的题（最硬的坏题）：")
n=0
for r in fw:
    if "选项只剩运算符" in r["判据"]:
        n+=1
        if n<=10: print("  #%s %s | %s" % (r["题号"], r["题干"][:60].replace("\n"," / "), r["选项"][:70]))
print("  小计:", n)
eq=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_lonely_eq2_20261206.csv",encoding="utf-8-sig")))
ch=[r for r in eq if r["题型"]=="choice"]
print("\n孤立等号里的选择题 %d 条：" % len(ch))
for r in ch[:20]:
    print("  #%s [%s] %s" % (r["题号"], r["来源"], r["题干"][:90].replace("\n"," / ")))
