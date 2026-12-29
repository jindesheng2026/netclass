# -*- coding: utf-8 -*-
"""D442 扫描 v2：答案被填进空位的几种口径"""
import re
import sqlite3
import unicodedata

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

IMG = re.compile(u'【IMG:[^】]*】')
BLANK = re.compile(u'(＿|_|．{2,}|　{2,}|（\\s*）|\\(\\s*\\))')
STOP = set(['A', 'B', 'C', 'D', 'AB', 'AD', 'BC', 'CD', 'BD', 'AC', '对', '错', '计算', '证明', '解', '略', '答案'])


def norm(v):
    v = IMG.sub('', v or '').strip()
    v = unicodedata.normalize('NFKC', v)
    v = re.sub(u'[\\s　]', '', v).strip(u'．。.,，;；:：')
    return v


rows = cur.execute("select id,stem,answer from questions where qtype='fill' and pickable=1 "
                   "and answer is not null and answer<>'' and stem is not null").fetchall()
v1, v2, v3 = [], [], []
for r in rows:
    a = norm(r['answer'])
    if len(a) < 2 or a in STOP:
        continue
    stem = r['stem'] or ''
    s = re.sub(u'[\\s　]', '', unicodedata.normalize('NFKC', IMG.sub('＃', stem)))
    if a not in s:
        continue
    if s.endswith(a):
        continue
    pos = s.find(a)
    left = s[max(0, pos - 3):pos]
    right = s[pos + len(a):pos + len(a) + 3]
    if re.search(u'[=＝]', left):
        v1.append((r['id'], a, left, right, stem))
    if BLANK.search(stem):
        # 空位标记与答案值相邻
        m = BLANK.search(stem)
        v2.append((r['id'], a, stem))
    if re.search(u'[=＝]', left) and (right[:1] in (u'，', u',', u'。', u'．', u'；', u'　') or re.match(u'c|m|k|g|℃|°|元|个|人|米|千米|千|万', right)):
        v3.append((r['id'], a, left, right, stem))

print('等号后接答案', len(v1), '题', len(set(x[0] for x in v1)))
print('含空位标记且答案在题干', len(v2), '题', len(set(x[0] for x in v2)))
print('等号+单位/标点紧邻', len(v3), '题', len(set(x[0] for x in v3)))
for x in v3[:10]:
    print('  #%s ans=%r …%r|%r… %r' % (x[0], x[1], x[2], x[3], x[4][:100]))
print('\n--- v1 样本 ---')
for x in v1[:10]:
    print('  #%s ans=%r …%r|%r…' % (x[0], x[1], x[2], x[3]))
con.close()
