# -*- coding: utf-8 -*-
u"""还有多少「答案卷」没被用上"""
import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
q = lambda s: c.execute(s).fetchone()[0]
print(u'resources 总数', q('SELECT count(*) FROM resources'))
print(u'is_answer_key=1 卷', q('SELECT count(*) FROM resources WHERE is_answer_key=1'))
print(u'  其中被 dup_of 合并掉', q('SELECT count(*) FROM resources WHERE is_answer_key=1 AND dup_of IS NOT NULL'))
print(u'  未合并（独立答案卷）', q('SELECT count(*) FROM resources WHERE is_answer_key=1 AND dup_of IS NULL'))
print(u'  这些卷共解析出', q('SELECT count(*) FROM questions WHERE resource_id IN (SELECT id FROM resources WHERE is_answer_key=1)'), u'题')
print(u'  其中有答案', q('SELECT count(*) FROM questions WHERE resource_id IN (SELECT id FROM resources WHERE is_answer_key=1) AND has_answer=1'))

print(u'\n配对候选 CSV 是否还在：')
for p in (r'data\export\答案反查_配对候选.csv',):
    print(u'  %s → %s' % (p, os.path.exists(p)))
    if os.path.exists(p):
        import csv
        rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
        print(u'    %d 对候选' % len(rows))

print(u'\n无答案卷里，同目录存在「答案」文件的卷（按路径前缀粗配）：')
n = 0
rows = c.execute("""SELECT DISTINCT r.id, r.path FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE q.pickable=1 AND q.has_answer=0""").fetchall()
print(u'  无答案卷 %d' % len(rows))
