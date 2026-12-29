# -*- coding: utf-8 -*-
"""R05 在池部分：18 题全文，判断是「真题被粘须知」还是「须知本身被当成题」"""
import sqlite3, re
DB = r'E:\jin\netclass\data\app.db'
KW = u'答题区域|答案无效|密封线|装订线|条形码粘贴|此卷只装订'
c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row
SQL = ("SELECT id,resource_id,stem,answer,analysis,qtype FROM questions WHERE pickable=1 AND ("
       "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
       "OR stem LIKE '%装订线%' OR stem LIKE '%条形码粘贴%' OR stem LIKE '%此卷只装订%')")
rows = [r for r in c.execute(SQL) if re.search(KW, r['stem'] or '')]
print('在池命中 %d 题' % len(rows))
for r in rows:
    s = r['stem'] or ''
    m = re.search(KW, s)
    print('\n#%-8d rid=%-6d qtype=%-6s len=%d  关键词@%d' % (r['id'], r['resource_id'], r['qtype'], len(s), m.start()))
    print('  题干:', s[:400].replace('\n', ' ⏎ '))
    print('  答案:', (r['answer'] or '(空)')[:80])
c.close()
