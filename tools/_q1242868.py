import sqlite3, json, struct, os, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
q = c.execute("select id,resource_id,qtype,stem,images,options from questions where id=1242868").fetchone()
print("卷", q["resource_id"], "题型", q["qtype"])
print("题干:", (q["stem"] or "")[:200].replace("\n"," / "))
imgs = json.loads(q["images"] or "[]")
print("images:", imgs)
def px(p):
    with open(p, "rb") as f:
        h = f.read(26)
    w = struct.unpack(">I", h[16:20])[0]; ht = struct.unpack(">I", h[20:24])[0]
    return w, ht, os.path.getsize(p)
for rel in imgs:
    p = os.path.join(r"E:\jin\netclass\data", rel.replace("/", os.sep)) if not os.path.isabs(rel) else rel
    for cand in (p, os.path.join(r"E:\jin\netclass\data\media", os.path.basename(rel))):
        if os.path.exists(cand):
            print("  ", rel, px(cand)); break
    else:
        print("  缺失", rel)
