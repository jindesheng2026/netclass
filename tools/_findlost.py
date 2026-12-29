import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for kw in ("小明画了一条", "互相垂直的直线一共有", "一副三角尺可以拼成", "3.8×9.99", "把下面的角按从小到大"):
    hit = c.execute("SELECT id, resource_id, substr(stem,1,50) FROM questions WHERE stem LIKE ? LIMIT 3", ("%" + kw + "%",)).fetchall()
    print("%-22s → %s" % (kw, [(h[0], h[1], h[2]) for h in hit]))
print("\n卷 47649 题数", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=47649").fetchone()[0])
