# -*- coding: utf-8 -*-
u"""R01 严判据：真碎片 vs 表格数字行，避免误杀"""
import os, sys, re, sqlite3, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row

FRAG_LINE = re.compile(u'^[\\s　]*((?:[0-9][\\s　]*){1,4})$')
LOOSE_LET = re.compile(u'(?:[A-Z][\\s　]+){1,}[A-Z]')          # △A B C 型断字母
rows = c.execute("SELECT id,resource_id,seq,pickable,stem FROM questions WHERE stem LIKE '%1 1 1%'").fetchall()

strict, rest = [], []
for r in rows:
    s = r['stem'] or u''
    lines = [l.strip() for l in s.split(u'\n')]
    frag = [l for l in lines if FRAG_LINE.match(l)]
    if frag and LOOSE_LET.search(s):
        nums = re.findall(u'[0-9]', u''.join(frag))
        strict.append((r, len(frag), len(nums)))
    else:
        rest.append(r)

print(u'严判据命中（真碎片）%d 条，在池 %d' % (len(strict), sum(1 for x in strict if x[0]['pickable'])))
print(u'其余 %d 条（表格/分数/误伤，保留）' % len(rest))
print(u'\n--- 严判据样本 ---')
for r, nl, nn in strict[:10]:
    print(u'#%s rid=%s pick=%s  碎片行%d 数字%d' % (r['id'], r['resource_id'], r['pickable'], nl, nn))
    print(u'   ' + (r['stem'] or u'').replace(u'\n', u' ⏎ ')[:130])
