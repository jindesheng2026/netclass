# -*- coding: utf-8 -*-
u"""题型体检：qtype 与 options 是否自相矛盾"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
print(u'在池各题型 × 是否有选项：')
for r in c.execute("""SELECT qtype,
        SUM(CASE WHEN options IS NULL OR options IN ('','[]','{}','null') THEN 1 ELSE 0 END) no_opt,
        SUM(CASE WHEN options IS NOT NULL AND options NOT IN ('','[]','{}','null') THEN 1 ELSE 0 END) has_opt
        FROM questions WHERE pickable=1 GROUP BY qtype"""):
    print(u'  %-8s 无选项 %6d  有选项 %6d' % (r['qtype'], r['no_opt'], r['has_opt']))

print(u'\nfill 但带选项的，答案形态：')
rows = c.execute("""SELECT id,resource_id,answer,has_answer FROM questions WHERE pickable=1 AND qtype='fill'
                    AND options IS NOT NULL AND options NOT IN ('','[]','{}','null')""").fetchall()
cnt = collections.Counter()
for r in rows:
    a = (r['answer'] or u'').strip()
    if r['has_answer'] == 0 or not a:
        cnt['无答案'] += 1
    elif re.fullmatch(u'[A-D]', a.upper()):
        cnt['答案是单字母'] += 1
    else:
        cnt['答案非字母'] += 1
for k, v in cnt.most_common():
    print(u'  %-14s %d' % (k, v))
print(u'  fill 带选项合计 %d' % len(rows))
print(u'\nsolve 但带选项：',
      c.execute("""SELECT count(*) FROM questions WHERE pickable=1 AND qtype='solve'
                   AND options IS NOT NULL AND options NOT IN ('','[]','{}','null')""").fetchone()[0])
