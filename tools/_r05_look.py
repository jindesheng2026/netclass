# -*- coding: utf-8 -*-
"""R05 探查：题干里含「答题区域/答案无效/密封线/装订线/条形码粘贴/此卷只装订」"""
import sqlite3, re, collections
DB = r'E:\jin\netclass\data\app.db'
KW = u'答题区域|答案无效|密封线|装订线|条形码粘贴|此卷只装订'
c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row
SQL = ("SELECT id,resource_id,stem,answer,analysis,qtype,pickable,has_answer FROM questions WHERE "
       "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
       "OR stem LIKE '%装订线%' OR stem LIKE '%条形码粘贴%' OR stem LIKE '%此卷只装订%'")
rows = [r for r in c.execute(SQL) if re.search(KW, r['stem'] or '')]
print('命中 %d 题 / %d 卷' % (len(rows), len({r['resource_id'] for r in rows})))
print('在池 %d，有答案 %d' % (sum(1 for r in rows if r['pickable'] == 1),
                            sum(1 for r in rows if r['has_answer'] == 1)))

# 关键词在题干中的位置：首句 vs 尾部 vs 中间
def pos(r):
    s = r['stem'] or ''
    m = re.search(KW, s)
    if not m:
        return '?'
    if m.start() < 12:
        return 'A_开头即须知'
    if m.start() > len(s) - 60:
        return 'B_尾部须知'
    return 'C_中间'

cnt = collections.Counter(pos(r) for r in rows)
print('\n位置分布：')
for k, v in cnt.most_common():
    print('  %-14s %d 题' % (k, v))

lens = sorted(len(r['stem'] or '') for r in rows)
print('\n题干长度 min/median/max：%d / %d / %d' % (lens[0], lens[len(lens) // 2], lens[-1]))
print('题干 <40 字：%d 题' % sum(1 for l in lens if l < 40))
print('题干含问号：%d 题' % sum(1 for r in rows if u'？' in (r['stem'] or '') or '?' in (r['stem'] or '')))

print('\n— 抽 8 条 —')
for r in rows[:8]:
    s = r['stem'] or ''
    print('\n#%-8d rid=%-6d pick=%d ans=%d len=%d qtype=%s'
          % (r['id'], r['resource_id'], r['pickable'], r['has_answer'], len(s), r['qtype']))
    print('  ', s[:220].replace('\n', ' ⏎ '))
    print('   答案:', (r['answer'] or '(空)')[:50])
c.close()
