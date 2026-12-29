# -*- coding: utf-8 -*-
"""D442 扫描 v3：答案值紧跟题干最后一个等号（= 空位处）"""
import re
import sqlite3
import unicodedata

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

IMG = re.compile(u'【IMG:[^】]*】')
STOP = set(['A', 'B', 'C', 'D', 'AB', 'AD', 'BC', 'CD', 'BD', 'AC', '对', '错', '计算', '证明', '解', '略', '答案', '无'])


def norm(v):
    v = IMG.sub('', v or '').strip()
    v = unicodedata.normalize('NFKC', v)
    v = re.sub(u'[\\s　]', '', v).strip(u'．。.,，;；:：')
    return v


rows = cur.execute("select id,stem,answer,analysis from questions where qtype='fill' and pickable=1 "
                   "and answer is not null and answer<>'' and stem is not null").fetchall()
hit = []
for r in rows:
    a = norm(r['answer'])
    if len(a) < 1 or a in STOP or len(a) > 12:
        continue
    stem = r['stem'] or ''
    flat = IMG.sub('＃', stem)
    eq = [m.start() for m in re.finditer(u'[=＝]', flat)]
    if not eq:
        continue
    last = eq[-1]
    seg = flat[last + 1:last + 1 + 20]
    seg2 = re.sub(u'[\\s　]', '', seg)
    if not seg2.startswith(a):
        continue
    rest = seg2[len(a):]
    # 值后紧跟单位/标点/下划线/句号
    ok_unit = bool(re.match(u'(°|℃|Ω|cm|m|km|dm|mm|kg|g|N|V|A|W|J|s|h|min|元|个|人|米|千米|分米|厘米|毫米|平方|立方|度)', rest)) \
        or rest[:1] in (u'．', u'。', u'，', u',', u'；', u'、', u'＿', u'_')
    if not ok_unit:
        continue
    tail_after = re.sub(u'[\\s　]', '', IMG.sub('＃', flat[last + 1 + len(seg2):]))
    if len(tail_after) < 4:
        continue
    hit.append((r['id'], a, rest[:6], stem))
print('命中', len(hit), '题', len(set(h[0] for h in hit)))
for h in hit[:14]:
    print('  #%s ans=%r rest=%r\n     %r' % (h[0], h[1], h[2], h[3][:130]))
con.close()
