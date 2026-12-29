# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for kw in ("【IMG:scan_", "【IMG:tablefill_", "【IMG:x_", "【IMG:r_", "【IMG:diag_", ".emf", ".tiff"):
    n = c.execute("SELECT COUNT(*) FROM questions WHERE stem LIKE ? OR analysis LIKE ? OR answer LIKE ?", ('%'+kw+'%',)*3).fetchone()[0]
    print("题干/解析里含", kw, n)
