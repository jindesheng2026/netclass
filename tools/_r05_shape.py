# -*- coding: utf-8 -*-
"""R05 形态重判：只认卷首须知套话，不认「请将答案填在答题区域」这种原题表述"""
import sqlite3, re, collections, json
DB = r'E:\jin\netclass\data\app.db'

# 卷首须知套话（只这些才算出错；「请将答案填在答题区域」是原题自带，不算）
JUNK = re.compile(u'答卷前[，,]考生务必|条形码粘贴|条形码横贴|粘贴条形码|粘贴好|保持条形码|'
                  u'不按以上要求作答|答案无效|密封线|装订线|此卷只装订|超出答题区域书写|'
                  u'先将自己的姓名、考生号|考场号和座位号填写|试室号和座位号|'
                  u'试卷类型（A）填涂|用2B铅笔将试卷类型')
# 老口径（泛「答题区域」）用于对比
OLD = re.compile(u'答题区域|答案无效|密封线|装订线|条形码粘贴|此卷只装订')

c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row
SQL = ("SELECT id,resource_id,stem,answer,analysis,qtype,pickable,has_answer FROM questions WHERE "
       "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
       "OR stem LIKE '%装订线%' OR stem LIKE '%条形码粘贴%' OR stem LIKE '%此卷只装订%' "
       "OR stem LIKE '%答卷前%' OR stem LIKE '%条形码%'")
rows = list(c.execute(SQL))
print('宽口径候选 %d 题' % len(rows))
new = [r for r in rows if JUNK.search(r['stem'] or '')]
print('新口径（卷首须知套话）命中 %d 题 / %d 卷，在池 %d'
      % (len(new), len({r['resource_id'] for r in new}), sum(1 for r in new if r['pickable'] == 1)))


def shape(r):
    lines = [l.strip() for l in (r['stem'] or '').split('\n') if l.strip()]
    if not lines:
        return 'empty'
    marks = [i for i, l in enumerate(lines) if JUNK.search(l)]
    if not marks:
        return 'no_junk'
    if len(marks) == len(lines):
        return 'A_整题即须知'
    if marks[0] == 0 and any(not JUNK.search(l) for l in lines):
        return 'B_须知在前，后面还有正文'
    if marks[-1] == len(lines) - 1:
        return 'C_须知在尾'
    return 'D_须知夹在中间'


cnt = collections.Counter(shape(r) for r in new)
print('\n形态分布：')
for k, v in cnt.most_common():
    print('  %-22s %d 题' % (k, v))

for key in ('A_整题即须知', 'C_须知在尾'):
    grp = [r for r in new if shape(r) == key]
    print('\n— %s 抽 6 条 —' % key)
    for r in grp[:6]:
        print('\n#%-8d rid=%-6d pick=%d len=%d' % (r['id'], r['resource_id'], r['pickable'], len(r['stem'] or '')))
        print('  ', (r['stem'] or '')[:200].replace('\n', ' ⏎ '))

json.dump([r['id'] for r in new], open(r'E:\jin\netclass\data\_r05_ids.json', 'w'), ensure_ascii=False)
print('\n名单已写 data\\_r05_ids.json')
c.close()
