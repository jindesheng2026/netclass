# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import db
db.init_db()
c = sqlite3 = __import__("sqlite3")
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cols = [x[1] for x in conn.execute("PRAGMA table_info(questions)")]
print("src_seq 在列里:", "src_seq" in cols, "| 列数", len(cols))
print("src_seq 已回填:", conn.execute("SELECT COUNT(*) FROM questions WHERE src_seq IS NOT NULL").fetchone()[0])
print("总题:", conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print()
print("pending 待解析（docx/doc/pdf）:")
for r in conn.execute("""SELECT ext, COUNT(*) FROM resources WHERE dup_of IS NULL AND is_exam=1
                          AND parse_status='pending' AND stage IN ('小学','初中','高中') GROUP BY 1 ORDER BY 2 DESC"""):
    print("  ", r[0], r[1])
print()
print("候选测试卷（pending docx，名不含答案/解析，体积小）:")
for r in conn.execute("""SELECT id,name,size FROM resources WHERE dup_of IS NULL AND is_exam=1
        AND parse_status='pending' AND ext='.docx' AND stage IN ('初中')
        AND name NOT LIKE '%答案%' AND name NOT LIKE '%解析%' AND name NOT LIKE '%教师%'
        ORDER BY size ASC LIMIT 5"""):
    print("  ", r[0], r[2], r[1][:60])
