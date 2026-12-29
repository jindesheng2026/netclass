import json
d = json.load(open(r"E:\jin\netclass\data\_eqempty_scan.json", encoding="utf-8"))
print(type(d))
if isinstance(d, dict):
    for k in d: print("KEY", k, type(d[k]), len(d[k]) if hasattr(d[k],"__len__") else "")
    for k in d:
        v = d[k]
        if isinstance(v, list) and v: print(k, json.dumps(v[0], ensure_ascii=False)[:300])
else:
    print("list", len(d)); print(json.dumps(d[0], ensure_ascii=False)[:300])
