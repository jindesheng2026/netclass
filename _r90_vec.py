# -*- coding: utf-8 -*-
import sqlite3, sys, io, re
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
cur=con.cursor()
# 找含组合箭头 U+20D7 的题
rows=cur.execute("SELECT id,stem,answer FROM questions WHERE stem LIKE '%⃗%' OR answer LIKE '%⃗%' LIMIT 8").fetchall()
print("组合箭头⃗ 样本:", len(rows))
for r in rows: print(r['id'], "| ans=", repr(r['answer']), "|", (r['stem'] or '')[:80])
# 历史向量关键词
rows2=cur.execute("SELECT id,stem,answer FROM questions WHERE stem LIKE '%向量%' AND qtype='fill' LIMIT 8").fetchall()
print("\n向量 fill 样本:", len(rows2))
for r in rows2: print(r['id'], "| ans=", repr(r['answer']), "|", (r['stem'] or '')[:80])
con.close()
