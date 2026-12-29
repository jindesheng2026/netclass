# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for kw in ("scan_", "tablefill_", "x_", "r_", "diag_", "%.emf%", "%.tiff%"):
    n = c.execute("SELECT COUNT(*) FROM questions WHERE images LIKE ?", ('%'+kw+'%',)).fetchone()[0]
    print(kw, n)
print("--- resources 表里有没有图片字段引用")
cols = [r[1] for r in c.execute("PRAGMA table_info(resources)")]
print(cols)
for kw in ("scan_", "x_", "diag_", ".emf"):
    print(kw, c.execute("SELECT COUNT(*) FROM resources WHERE file LIKE ?", ('%'+kw+'%',)).fetchone()[0])
