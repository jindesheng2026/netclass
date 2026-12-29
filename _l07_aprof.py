# -*- coding: utf-8 -*-
import json
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
hit = json.load(open(r"E:\jin\netclass\data\_l06_hit.json", encoding='utf-8'))
print('A', len(hit['A']), 'B', len(hit['B']), 'C', len(hit['C']))

TAGS = [u'【题型', u'【点睛', u'【分析', u'【解答', u'【点评', u'【考点', u'【解析', u'【详解',
        u'【小问', u'【专题', u'【注意', u'【答案']
cnt = {}
for q, t in hit['A']:
    a = c.execute("select answer from questions where id=?", (q,)).fetchone()[0] or ''
    tag = 'OTHER'
    for k in TAGS:
        p = a.find(k)
        if p >= 0:
            tag = k
            break
    cnt[tag] = cnt.get(tag, 0) + 1
print('\nA 各标签首发：', cnt)

# 截断后为空/只剩图的比例
empty = imgonly = keep = 0
samples = []
for q, t in hit['A']:
    a = c.execute("select answer from questions where id=?", (q,)).fetchone()[0] or ''
    p = min([a.find(k) for k in TAGS if a.find(k) >= 0] or [-1])
    head = a[:p].strip() if p > 0 else ''
    if not head:
        empty += 1
        if len(samples) < 6:
            samples.append((q, 'EMPTY', a[:70].replace('\n', ' / ')))
    elif re.fullmatch(u'【IMG:[^】]*】', head):
        imgonly += 1
    else:
        keep += 1
print('A 截断后：空', empty, '只剩图', imgonly, '有内容', keep)
for s in samples:
    print('   ', s)

# B 细分：判断题符号型 vs 其它
sym = [b for b in hit['B'] if b[1] in (u'√', u'×', u'对', u'错', u'T', u'F', u'正确', u'错误')]
print('\nB 判断题符号型', len(sym), '其它', len(hit['B']) - len(sym))
others = [b for b in hit['B'] if b[1] not in (u'√', u'×', u'对', u'错', u'T', u'F', u'正确', u'错误')]
for b in others[:20]:
    print('   ', b[0], 'v=', b[1], repr(b[2]))
