# -*- coding: utf-8 -*-
u"""R01 分型：把 '1 1 1' 命中题拆成 角标下坠 / 分数拆行 / 表格数字 / 误伤"""
import os, sys, io, re, sqlite3, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,seq,stem,pickable FROM questions WHERE stem LIKE '%1 1 1%'").fetchall()

# 碎片行：整行只有 1~3 个单数字（可能带空格/顿号）
FRAG_LINE = re.compile(u'^[\\s　]*(?:[1-9]\\s*){1,4}$')
# 行末碎片：XXX 1 1 1（前面还有正文）
TAIL_FRAG = re.compile(u'(?<=\\S)[\\s　]+((?:[1-9][\\s　]*){2,4})\\s*$')
# 分数三行：上一行有 1 1 1 1 且下一行是纯分母数字
UPPER = re.compile(u'（?[A-D]．\\s*）?')

cnt = collections.Counter()
samples = collections.defaultdict(list)
for r in rows:
    s = r['stem'] or u''
    lines = [l.strip() for l in s.split(u'\n')]
    has_frag_line = any(FRAG_LINE.match(l) for l in lines)
    # 角标候选：碎片行前一行含连续大写字母 A B C 或 A B
    if has_frag_line:
        idx = next(i for i, l in enumerate(lines) if FRAG_LINE.match(l))
        prev = lines[idx - 1] if idx > 0 else u''
        letters = len(re.findall(u'[A-Z]', prev))
        if letters >= 2:
            cnt['A_ línea碎片+前有大写字母'] += 1
            if len(samples['A']) < 6: samples['A'].append((r, prev, lines[idx]))
        else:
            cnt['B_ 碎片行但前无字母（表格/分数）'] += 1
            if len(samples['B']) < 4: samples['B'].append((r, prev, lines[idx]))
    elif any(TAIL_FRAG.search(l) for l in lines):
        cnt['C_ 行末碎片'] += 1
        if len(samples['C']) < 4: samples['C'].append((r, u'', u''))
    else:
        cnt['D_ 其他（可能误伤）'] += 1
        if len(samples['D']) < 4: samples['D'].append((r, u'', u''))

print(u'总 %d' % len(rows))
for k, v in cnt.most_common():
    print(u'  %-32s %d' % (k, v))
for k in ('A', 'B', 'C', 'D'):
    print(u'\n===== %s =====' % k)
    for r, prev, frag in samples[k]:
        print(u'#%s rid=%s pick=%s' % (r['id'], r['resource_id'], r['pickable']))
        if prev:
            print(u'   prev : %s' % prev[:100])
            print(u'   frag : %s' % frag)
        else:
            print((r['stem'] or u'')[:100].replace('\n', u' ⏎ '))
