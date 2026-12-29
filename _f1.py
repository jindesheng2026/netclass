import csv, collections
p=r"E:\jin\netclass\data\export\图片丢失_同族_20261214.csv"
rows=list(csv.DictReader(open(p,encoding="utf-8-sig")))
print("总", len(rows), "列", list(rows[0].keys()))
for k in rows[0].keys():
    vals=collections.Counter((r[k] or "")[:14] for r in rows)
    if len(vals)<40: print("  ", k, vals.most_common(12))
