import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
rs = c.execute("""SELECT id,name,stage,grade,subject,edition,category,is_exam,parse_status,
                         question_count,answer_count,dup_of,quality
                  FROM resources WHERE id BETWEEN 738903 AND 738917""").fetchall()
print('#  rid     卷名                           学段 年级 科目 版本 类目  卷 状态     题  答  dup  qual')
for r in rs:
    print('%d %-30s %-4s %-4s %-4s %-5s %-6s %s %-8s %2d %2d %s %s' % (
        r['id'], r['name'][:30], r['stage'], r['grade'], r['subject'], r['edition'],
        r['category'], r['is_exam'], r['parse_status'], r['question_count'], r['answer_count'],
        r['dup_of'], r['quality']))
