import json
d=json.load(open(r"E:\jin\netclass\data\export\qc_scan_full.json",encoding="utf-8"))
print("扫", d["scanned"])
s=d["stat"]
for code,v in sorted(s.items(), key=lambda x:-x[1]):
    if v: print("%-4s %6d" % (code,v))
print("合计", sum(s.values()))
