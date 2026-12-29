# -*- coding: utf-8 -*-
"""D442 扫描 v4：用「同题副本互证」确认答案被填进空位"""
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


def flat(t):
    t = IMG.sub('＃', t or '')
    t = unicodedata.normalize('NFKC', t)
    return re.sub(u'[\\s　]', '', t)


rows = cur.execute("select id,stem,answer from questions where qtype='fill' and answer is not null and answer<>'' "
                   "and stem is not null").fetchall()
print('fill 题', len(rows))

cands, blanks = [], {}
for r in rows:
    a = norm(r['answer'])
    if len(a) < 1 or len(a) > 12 or a in STOP:
        continue
    f = flat(r['stem'])
    n = f.count(a)
    m = list(re.finditer(u'[=＝][ 　]*(%s)' % re.escape(a), f))
    if m and n == 1:
        pos = m[-1].start(1)
        cands.append((r['id'], pos, a, f))
    # 只登记「不含该值」的行当潜在空位副本
    bl = {}
    key = f
    blanks.setdefault(key, []).append(r['id'])

print('候选中（唯一出现且紧跟等号）', len(cands))
# 互证：把值挖掉后的键，找不含该值的同键行
keymap = {}
for r in rows:
    a = norm(r['answer'])
    if len(a) < 1 or len(a) > 12 or a in STOP:
        continue
    f = flat(r['stem'])
    if f.count(a) == 0:
        keymap.setdefault(f, []).append(r['id'])

ok = []
for qid, pos, a, f in cands:
    stripped = f[:pos] + f[pos + len(a):]
    if stripped in keymap:
        ok.append((qid, pos, a, f, stripped, keymap[stripped]))
print('副本互证通过', len(ok), '题')
for x in ok[:10]:
    print('  #%s ans=%r 空位副本=%s' % (x[0], x[2], x[5][:3]))
    print('     %r' % x[3][:120])

