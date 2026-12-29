import csv, collections, re
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\图片丢失_同族_20261214.csv",encoding="utf-8-sig")))
kw=("折叠","纸片","对折","翻折","沿")
hit=[r for r in rows if any(k in (r["题干"] or "") for k in kw)]
print("折叠/纸片/对折/翻折类", len(hit))
rids=collections.Counter(r["卷ID"] for r in hit)
print("涉及卷", len(rids), rids.most_common(8))
for r in hit[:6]:
    print(" ", r["题号"], r["卷ID"], r["题序"], r["qtype"], (r["题干"] or "")[:80].replace("\n"," "))
