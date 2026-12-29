import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
q = ("EXPLAIN QUERY PLAN SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1 "
     "AND COALESCE(opts_bad,0)=0")
print(c.execute(q, (37773,)).fetchall())
