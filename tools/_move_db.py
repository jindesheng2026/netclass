# -*- coding: utf-8 -*-
"""移动后同步 resources.path（先备份旧值）"""
import json, os, sqlite3, datetime
DONE = json.load(open(r"E:\jin\netclass\data\_move_done.json", encoding="utf-8"))
c = sqlite3.connect(r"E:\jin\netclass\data/app.db"); c.row_factory = sqlite3.Row

bak = []
for p in DONE:
    r = c.execute("SELECT id, path FROM resources WHERE id=?", (int(p["卷id"]),)).fetchone()
    if r: bak.append({"id": r["id"], "old_path": r["path"], "new_path": p["dst"]})
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
bp = r"E:\jin\netclass\data\backup\归档修正_path_%s.json" % ts
json.dump(bak, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份 %d 条旧 path → %s" % (len(bak), bp))

for p in DONE:
    c.execute("UPDATE resources SET path=? WHERE id=?", (p["dst"], int(p["卷id"])))
c.commit()

bad = []
for p in DONE:
    r = c.execute("SELECT id, path FROM resources WHERE id=?", (int(p["卷id"]),)).fetchone()
    if r["path"] != p["dst"] or not os.path.exists(r["path"]):
        bad.append((p["卷id"], r["path"]))
print("库 path 已更新 %d 卷；不一致或文件缺失 %d 卷" % (len(DONE), len(bad)))
for b in bad: print("  异常:", b)
print("未移动的 2 卷现状:")
for rid in (9379, 21231):
    r = c.execute("SELECT id, name, path FROM resources WHERE id=?", (rid,)).fetchone()
    print("  #%s %s | 存在=%s" % (r["id"], r["name"][:36], os.path.exists(r["path"])))
