# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("删前:", c.execute("select id,user_id,grade,subject,title,created_at from paper_drafts order by id").fetchall())
k = c.execute("delete from paper_drafts where id in (677,678,679)").rowcount
c.commit()
print("删测试草稿:", k)
print("删后:", c.execute("select id,user_id,title from paper_drafts order by id").fetchall())
