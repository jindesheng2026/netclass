# -*- coding: utf-8 -*-
"""题干污染清洗（规则 34）：截断题干尾部粘着的讲义结构文本
用法: python tools\clean_stem_noise.py [--run] [--limit N]
匹配：行首/空白后的 题型N、易错点N、重难点N、考点训练、分层练习、解题技巧、方法点拨、思路点拨、知识梳理、典例、变式、页 N
安全：只在位置 >12 且前缀 >=12 字、前缀含设问信号（？/?/求/则/计算/解/证明/）/（ ））时截断；原文写 CSV 可回滚。
"""
import sqlite3, re, sys, csv, time

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干污染清洗_明细_20261205.csv'
RUN = '--run' in sys.argv
LIMIT = 0
if '--limit' in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index('--limit') + 1])

MARK = re.compile(
    r'(?:^|\n|\s{2,})((?:题\s*型|易错点|重难点|考点训练|分层练习|解题技巧|方法点拨|思路点拨|'
    r'知识梳理|典例|例题精讲|考点归纳)\s*[一二三四五六七八九十百0-9]{0,3}|'
    r'页\s*[0-9一二三四五六七八九十]{1,3})')
SIGNAL = re.compile(r'[？?]|求|则|计算|化简|解方程|证明|说明理由|（\s*）|\(\s*\)')

c = sqlite3.connect(DB, timeout=120)
c.execute('PRAGMA busy_timeout=120000')
c.text_factory = str
cur = c.cursor()

rows = cur.execute("""select q.id, q.stem, q.pickable from questions q
    where q.stem like '%题型%' or q.stem like '%易错点%' or q.stem like '%重难点%'
       or q.stem like '%解题技巧%' or q.stem like '%考点训练%' or q.stem like '%分层练习%'
       or q.stem like '%方法点拨%' or q.stem like '%思路点拨%' or q.stem like '%知识梳理%'
       or q.stem like '%典例%' or q.stem like '%考点归纳%'
       or q.stem like '%页 %'""").fetchall()
print('候选', len(rows), flush=True)

plan = []
skip_pos = skip_sig = 0
for qid, stem, pk in rows:
    m = MARK.search(stem)
    if not m:
        skip_pos += 1
        continue
    pos = m.start(1)
    if pos < 12:
        skip_pos += 1
        continue
    head = stem[:pos].rstrip()
    if len(head) < 12 or not SIGNAL.search(head):
        skip_sig += 1
        continue
    plan.append((qid, pk, m.group(1).strip(), stem, head))
print('可截断', len(plan), '位置不符', skip_pos, '无设问信号', skip_sig, flush=True)
print('池内可截断', sum(1 for p in plan if p[1] == 1), flush=True)

for x in plan[:5]:
    print('---', x[0], '标记=', x[2], '原长', len(x[3]), '新长', len(x[4]))
    print('  截断后尾部:', x[4][-60:].replace('\n', ' '))

if RUN:
    t = time.time()
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题目id', '池内', '命中标记', '原长', '新长', '原题干', '新题干'])
        w.writerows([[p[0], p[1], p[2], len(p[3]), len(p[4]), p[3], p[4]] for p in plan])
    n = 0
    for qid, pk, mark, old, new in plan:
        cur.execute('update questions set stem=? where id=?', (new, qid))
        n += 1
    c.commit()
    print('已截断', n, '题，用时 %.1fs' % (time.time() - t))
    print('明细（含原文，可回滚）', OUT)
