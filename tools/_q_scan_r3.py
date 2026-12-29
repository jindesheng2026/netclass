# -*- coding: utf-8 -*-
"""R3：fill/choice 判错 —— 答案含「答：/解：」的题，题干是否真有填空线"""
import sqlite3, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
rows = c.execute(
    "SELECT id, resource_id, qtype, stem, answer FROM questions WHERE qtype IN ('fill','choice','judge') "
    "AND has_answer=1 AND LENGTH(answer)>18 AND (answer LIKE '%答：%' OR answer LIKE '%解：%')").fetchall()
blank = re.compile(r'_{2,}|＿{2,}|\(\s*\)|（\s*）')
n_blank = sum(1 for r in rows if blank.search(r['stem'] or ''))
print('候选 %d 题；题干有填空线/括号 %d 题，无填空线 %d 题' % (len(rows), n_blank, len(rows) - n_blank))
print('\n无填空线样例（这些题 qtype 应为 solve）:')
k = 0
for r in rows:
    if not blank.search(r['stem'] or ''):
        k += 1
        if k <= 6:
            print('  #%d %s | 题干: %s' % (r['id'], r['qtype'], (r['stem'] or '')[:60].replace('\n', ' ')))
print('\n无填空线共 %d 题，涉及卷 %d 份' % (k, len({r['resource_id'] for r in rows if not blank.search(r['stem'] or '')})))
