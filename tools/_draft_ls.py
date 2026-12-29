import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for r in c.execute("SELECT id,title,created_at FROM paper_drafts ORDER BY id DESC LIMIT 5"):
    print(r["id"], r["title"][:44], r["created_at"])
