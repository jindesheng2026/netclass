import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('book_term 分布（七年级数学）:')
for r in c.execute("SELECT book_term, COUNT(*) FROM resources WHERE subject='数学' AND grade='七年级' GROUP BY 1 ORDER BY 2 DESC LIMIT 8"):
    print(' ', repr(r[0]), r[1])
print('七上/七下本批 46 卷 book_term:')
print(' ', c.execute("SELECT book_term, COUNT(*) FROM resources WHERE id BETWEEN 738871 AND 738917 GROUP BY 1").fetchall())
