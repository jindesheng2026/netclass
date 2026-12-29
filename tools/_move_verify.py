import sqlite3, os, json, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
done = json.load(open(r"E:\jin\netclass\data\_move_done.json", encoding="utf-8"))
mism = []
for p in done:
    r = c.execute("SELECT id,name,path,stage,grade FROM resources WHERE id=?", (int(p["卷id"]),)).fetchone()
    rel = r["path"].replace(r"D:\资料库\01 教学资源\\", "")
    seg = rel.split("\\")
    if seg[0] != (r["stage"] or "") or seg[1] != (r["grade"] or ""):
        mism.append((r["id"], seg[0], seg[1], r["stage"], r["grade"]))
print("移动后 目录学段年级 与 stage/grade 一致：%d/%d" % (len(done)-len(mism), len(done)))
for m in mism: print("  不一致", m)
# 源目录空壳
srcs = collections.Counter(os.path.dirname(p["src"]) for p in done)
empty = [d for d in srcs if os.path.isdir(d) and not os.listdir(d)]
print("移动后变空的源目录：%d" % len(empty))
for d in empty: print("   ", d)
