import csv,io
p=r"E:\jin\netclass\data\export\选项图堆题干_重排_20261214.csv"
rows=list(csv.reader(io.open(p,encoding="utf-8-sig")))
print("行数",len(rows)); print("表头",rows[0][:8])
hit=[r for r in rows[1:] if "2100421" in ",".join(r)]
print("命中2100421:",len(hit))
for r in hit[:3]: print([x[:80] for x in r[:8]])
