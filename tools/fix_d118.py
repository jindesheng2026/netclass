# -*- coding: utf-8 -*-
r"""fix_d118.py —— 度符号 o -> °
仅处理题干含"角"或"∠"且命中 \d o 的题，55 条量级，已抽验。
规则：(\d)\s*o(?![a-zA-Z]) -> \1°
"""
import sqlite3, re, sys

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
RE_D = re.compile(r'(\d)\s*o(?![a-zA-Z])')

c = sqlite3.connect(DB)
rows = []
for qid, stem in c.execute('select id,stem from questions where pickable=1'):
    stem = stem or ''
    s = re.sub(r'\s+', '', stem)
    if not (('角' in s) or ('∠' in s)):
        continue
    if not RE_D.search(stem):
        continue
    rows.append((qid, stem, RE_D.sub(r'\1°', stem)))

print('命中 %d 题' % len(rows))
for qid, a, b in rows[:10]:
    m = RE_D.search(a)
    print('  #%d  %s  ->  %s' % (qid, m.group(0), RE_D.sub(r'\1°', m.group(0))))

if APPLY:
    for qid, a, b in rows:
        c.execute('update questions set stem=? where id=?', (b, qid))
    c.commit()
    print('\n已更新 %d 题' % len(rows))
else:
    print('\ndry-run，加 --apply 执行')
c.close()
