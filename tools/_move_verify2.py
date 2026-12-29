import sqlite3, os, json
ROOT = "D:" + chr(92) + "资料库" + chr(92) + "01 教学资源"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
done = json.load(open(r"E:\jin\netclass\data\_move_done.json", encoding="utf-8"))
mism = []
for p in done:
    r = c.execute("SELECT id,path,stage,grade FROM resources WHERE id=?", (int(p["卷id"]),)).fetchone()
    seg = os.path.relpath(r["path"], ROOT).split(chr(92))
    if seg[0] != (r["stage"] or "") or seg[1] != (r["grade"] or ""):
        mism.append((r["id"], seg[0], seg[1], r["stage"], r["grade"]))
print("目录学段年级 与 stage/grade 一致：%d/%d" % (len(done) - len(mism), len(done)))
for m in mism[:5]: print("  不一致", m)
