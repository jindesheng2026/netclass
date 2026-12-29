import json
d = json.load(open(r"E:\jin\netclass\data\_stem_headcut.json", encoding="utf-8"))
print(type(d), len(d) if hasattr(d,"__len__") else "")
if isinstance(d, dict):
    for k,v in d.items():
        print("KEY", k, type(v), (len(v) if hasattr(v,"__len__") else v))
        if isinstance(v, list) and v: print(json.dumps(v[0], ensure_ascii=False)[:500])
else:
    print(json.dumps(d[0], ensure_ascii=False)[:600])
