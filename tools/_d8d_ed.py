import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
print('--- 15 卷 book_term ---')
for r in c.execute("SELECT id,book_term,chapter,unit FROM resources WHERE id BETWEEN 738903 AND 738917"):
    print(r['id'], repr(r['book_term']), repr(r['chapter']), repr(r['unit']))
print('--- 七上 31 卷 book_term 抽样 ---')
for r in c.execute("SELECT id,book_term,edition FROM resources WHERE id BETWEEN 738871 AND 738902 LIMIT 6"):
    print(r['id'], repr(r['book_term']), r['edition'])
print('--- 全库 edition 值（数学、七年级、试卷）前 15 ---')
for r in c.execute("""SELECT edition, COUNT(*) n FROM resources WHERE subject='数学' AND grade='七年级'
                      AND is_exam=1 GROUP BY 1 ORDER BY 2 DESC LIMIT 15"""):
    print('%-10r %d' % (r['edition'], r['n']))
