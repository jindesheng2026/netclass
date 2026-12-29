# -*- coding: utf-8 -*-
"""has_answer=1 但 answer 为空（会被真抽中且无答案）—— 257 条明细"""
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT q.id, q.resource_id, q.seq, q.qtype, q.answer, q.analysis,
                             q.pickable, r.subject, r.grade
                      FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
                      WHERE q.has_answer=1 AND (q.answer IS NULL OR TRIM(q.answer)='')""").fetchall()
print('共', len(rows))
from collections import Counter
print('按学科', Counter((r['subject'] or '?') for r in rows))
print('pickable', Counter(r['pickable'] for r in rows))
print('answer 原始值形态', Counter(repr(r['answer']) for r in rows))
print('有空解析', sum(1 for r in rows if (r['analysis'] or '').strip()))
print('\n前 20 条:')
for r in rows[:20]:
    print('  id%-8d rid%-7d seq%-4d %-6s ans=%-6r an=%r' % (
        r['id'], r['resource_id'], r['seq'], r['qtype'], r['answer'], (r['analysis'] or '')[:50]))
