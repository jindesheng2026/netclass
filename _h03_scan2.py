# -*- coding: utf-8 -*-
"""D441：报题源卷核对 + 全库 ⊥ 族扫描（精确）"""
import os
import re
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import sqlite3
import textkit

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

print('--- 报题源卷：同一 PDF 里 ⊥ 与 ^ 的分布 ---')
p = cur.execute('select path from resources where id=736378').fetchone()['path']
lines, media = textkit.extract_text_lines(p, media_dir=None, prefix='x')
print('行数', len(lines), '文件', os.path.basename(p))
nperp = sum(ln.count(u'⊥') for ln in lines)
ncaret = sum(ln.count('^') for ln in lines)
print('整卷 ⊥ 出现 %d 次，^ 出现 %d 次' % (nperp, ncaret))
for ln in lines:
    if u'OD' in ln and ('^' in ln or u'⊥' in ln):
        print('  样例:', ln[:120])
        break

print('\n--- 全库精确 ⊥ 族 ---')
PERP = re.compile(u'(?<![A-Za-z0-9])([A-Z][A-Z0-9]{0,2})\\s*\\^\\s*([A-Z][A-Z0-9]{0,2})(?![0-9A-Za-z])')
qs, occ = set(), 0
samples = []
for r in cur.execute("select id,stem,analysis,options from questions where stem like '%^%' or analysis like '%^%' or options like '%^%'"):
    hit = 0
    for f in ('stem', 'analysis', 'options'):
        t = r[f] or ''
        ms = PERP.findall(t)
        if ms:
            hit += len(ms)
            if len(samples) < 16 and f == 'stem':
                m = PERP.search(t)
                samples.append((r['id'], f, t[max(0, m.start() - 30):m.end() + 20].replace('\n', '⏎')))
    if hit:
        qs.add(r['id'])
        occ += hit
print('命中题 %d，处数 %d' % (len(qs), occ))
for it in samples:
    print('  #%s [%s] %r' % it)
print('样本里带数字/括号的误伤检查：')
bad = 0
for r in cur.execute("select id,stem,analysis from questions where stem like '%^%' or analysis like '%^%' limit 20000"):
    for f in ('stem', 'analysis'):
        t = r[f] or ''
        for m in PERP.finditer(t):
            seg = t[m.start():m.end()]
            if re.search(u'\\^\\s*[\\(\\d]', seg):
                bad += 1
print('  误伤候选', bad)
con.close()
