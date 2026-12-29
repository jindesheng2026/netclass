import json,io
rows=json.load(io.open(r"E:\jin\netclass\data\kp_seed.json",encoding="utf-8"))
print("条数",len(rows),"字段",list(rows[0].keys()))
for r in rows[:3]: print(r)
print("--- 有章字段？",[k for k in rows[0].keys() if "章" in k or "chap" in k.lower()])
