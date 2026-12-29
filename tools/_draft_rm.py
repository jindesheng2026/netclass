import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM paper_drafts WHERE id=690"); c.commit()
print("删除回归草稿 690；剩余:", c.execute("SELECT COUNT(*) FROM paper_drafts").fetchone()[0])
