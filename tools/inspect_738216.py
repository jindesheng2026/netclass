# -*- coding: utf-8 -*-
r"""inspect_738216.py —— 738216 全卷缺陷体检"""
import re, sqlite3
DB = r'E:\jin\netclass\data\app.db'
RID = 738216
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("select * from questions where resource_id=? order by seq", (RID,)).fetchall()
print('共 %d 题' % len(rows))
bad = 0
for r in rows:
    s = r['stem'] or ''
    probs = []
    if 'Ð' in s: probs.append('Ð乱码x%d' % s.count('Ð'))
    if chr(0xFFFD) in s: probs.append('FFFDx%d' % s.count(chr(0xFFFD)))
    if re.search(r'°\s*\d|\d\s*°', s): probs.append('°错位x%d' % len(re.findall(r'°\s*\d|\d\s*°', s)))
    if re.search(r'[页]\s*$', s.strip()): probs.append('尾页脚')
    if '共' in s and '页' in s[-12:]: probs.append('尾共X页')
    if re.search(r'第\s*\d+\s*页', s): probs.append('第X页')
    if '北师大版' in s and len(s) < 40: probs.append('卷首说明')
    if re.search(r'【IMG:[^】]+】\s*$', s.strip()) and len(s) < 30: probs.append('只剩图')
    if '–' in s or '—' in s:
        pass
    t = s[:40].replace('\n', ' ')
    if probs:
        bad += 1
        print('  #%d seq%-2d pk%s len%3d %s | %s' % (r['id'], r['seq'], r['pickable'], len(s), '、'.join(probs), t))
print('\n有缺陷 %d / %d' % (bad, len(rows)))
print('\n=== 完整题干抽查（池内前 8 题）===')
for r in rows[:8]:
    print('\n#%d seq%d pk%s' % (r['id'], r['seq'], r['pickable']))
    print((r['stem'] or '')[:400].replace('\n', ' ⏎ '))
    if r['options'] and r['options'] != '[]':
        print('  选项:', (r['options'] or '')[:200])
c.close()
