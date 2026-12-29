# -*- coding: utf-8 -*-
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
print('resources 总数', con.execute('SELECT COUNT(*) FROM resources').fetchone()[0])
print('internal_only=1', con.execute('SELECT COUNT(*) FROM resources WHERE internal_only=1').fetchone()[0])
# 名称带「答案」且已解析出题的卷
rows = con.execute("""SELECT id, name, parse_status, question_count, internal_only, stage, subject
                      FROM resources WHERE name LIKE '%答案%' AND question_count>0""").fetchall()
print('\n名称含「答案」且解析出题的卷：', len(rows))
for r in rows[:15]:
    print('  %s %r st=%s q=%s io=%s' % (r['id'], r['name'][:40], r['parse_status'], r['question_count'], r['internal_only']))
# 该卷的题目在池内
r = con.execute("SELECT COUNT(*) c, SUM(pickable) p FROM questions WHERE resource_id=53640").fetchone()
print('\n卷53640 题 %d，pickable %d' % (r['c'], r['p'] or 0))
# 池内来自答案卷的题
tot = con.execute("""SELECT COUNT(*) c FROM questions q JOIN resources r ON r.id=q.resource_id
                     WHERE r.name LIKE '%答案%' AND q.pickable=1""").fetchone()
print('池内来自「答案」卷的题：', tot['c'])
