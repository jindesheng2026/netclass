import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for rid in (732698, 732838, 732844, 733088, 734410, 736796, 736795):
    r = c.execute("SELECT id, name, path, ext, stage, grade, subject FROM resources WHERE id=?", (rid,)).fetchone()
    print(rid, r["ext"], r["stage"], r["grade"], r["subject"], "|", (r["name"] or "")[:52])
    print("     ", r["path"])
