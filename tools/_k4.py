import json,io,collections
rows=json.load(io.open(r"E:\jin\netclass\data\kp_seed.json",encoding="utf-8"))
print("九上章节：")
for r in rows:
    if r["vol"]=="九上": print("  %s-%s ch%s %s | kp=%s"%(r["vol"],r["section"],r["chapter"],r["chapter_name"],r["kp"]))
