import csv,io
p=r"E:\jin\netclass\data\export\kp按节_卷级映射_20261205.csv"
for r in csv.reader(io.open(p,encoding="utf-8-sig")):
    if r and r[0] in ("15521","16187","732091","736122"): print(r)
