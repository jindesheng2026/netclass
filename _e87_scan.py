# -*- coding: utf-8 -*-
"""D438 step3: 全库扫「字母+四位年份」且无 ^ 的指数丢失候选"""
import sqlite3
import re
import collections
import json

RX = re.compile(u'([A-Za-z])((?:19|20)[0-9]{2})')
BAD_AFTER = u'年月日届版号次元'
IMG_TAG = re.compile(u'【(?:IMG|FIG):[^】]*】')

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
rows = cur.execute("""select q.id,q.resource_id,q.stem,q.answer,q.analysis,q.pickable,q.sub
                      from questions q left join resources r on r.id=q.resource_id
                      where q.stem glob '*[A-Za-z]20[0-9][0-9]*'
                         or q.stem glob '*[A-Za-z]19[0-9][0-9]*'""").fetchall()
print('SQL 粗筛', len(rows))

hits = []
for qid, rid, stem, ans, ana, pk, sub in rows:
    s = IMG_TAG.sub(' ', stem or '')
    for m in RX.finditer(s):
        nxt = s[m.end():m.end() + 1]
        if nxt in BAD_AFTER:
            continue
        # 「x2022」前不能是数字，避免 3.2022 之类
        prev = s[m.start() - 1:m.start()]
        if prev.isdigit() or prev == '.':
            continue
        hits.append({'id': qid, 'rid': rid, 'sub': sub, 'pickable': pk,
                     'letter': m.group(1), 'num': m.group(2),
                     'ctx': s[max(0, m.start() - 30):m.end() + 30].replace('\n', ' ')})
        break
print('候选', len(hits), '涉及题', len({h['id'] for h in hits}), '卷', len({h['rid'] for h in hits}))
print('学科', collections.Counter(h['sub'] for h in hits).most_common(8))
print('在池', sum(1 for h in hits if h['pickable']))
print('年份', collections.Counter(h['num'] for h in hits).most_common(8))
json.dump(hits, open(r"E:\jin\netclass\data\export\_d438_hits.json", 'w', encoding='utf-8'), ensure_ascii=False)
for h in hits[:16]:
    print(' #%s %s %s' % (h['id'], h['letter'] + h['num'], h['ctx']))
con.close()
