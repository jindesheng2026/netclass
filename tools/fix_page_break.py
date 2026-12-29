# -*- coding: utf-8 -*-
r"""fix_page_break.py —— 「页」独占行造成的跨页断行

形态：题干被页脚「页」切开
  · 中文词被切断： `增\n页\n强`           → 删掉页标记，直接拼接
  · 后接下一题编号： `34．A\n页\n35．B`   → 截断（后半已是下一题）
  · 后接广告：       `…\n页\n微信号：xxx` → 截断
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\跨页断行_20261205.csv'
APPLY = '--apply' in sys.argv

PG = re.compile(r'\n[ \t]*页[ \t]*\n')
NEXTQ = re.compile(r'\s*\d+\s*[、．.]\s*\S')
AD = re.compile(r'\s*(微信|公众号|QQ|扫码|关注|瑾言|资料库)')
HAN = re.compile(r'[\u4e00-\u9fa5]')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select id,resource_id,seq,stem from questions where pickable=1 and stem like '%'||char(10)||'页'||char(10)||'%'").fetchall()

TAIL = re.compile(r'\n[ \t]*页[ \t]*$')
cut, join, drop = [], [], []
for r in rows:
    s = r['stem']
    new = TAIL.sub('', s)                     # 末尾孤立的「页」直接删
    bad = False
    while True:
        m = PG.search(new)
        if not m:
            break
        i, j = m.start(), m.end()
        after = new[j:j + 10]
        if NEXTQ.match(after) or AD.match(after):
            bad = True                        # 后半已是下一题/广告，不能拼
            break
        prev = new[i - 1] if i > 0 else ''
        if HAN.match(prev) and HAN.match(after[:1] or ' '):
            new = new[:i] + new[j:]           # 中文词被切断，直接接上
        else:
            new = new[:i] + '\n' + new[j:]    # 否则保留一个换行
    if bad or len(new) < 20:
        drop.append(r); continue
    if new != s:
        join.append((r, new))

print('共 %d 题：改写 %d，出池 %d' % (len(rows), len(join), len(drop)))
for r, n in join[:6]:
    print('  #%d 卷%d' % (r['id'], r['resource_id']))
    print('    %r' % (r['stem'][-70:]))
    print(' -> %r' % (n[-70:]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '处置', '原题干', '新题干'])
    for r, n in join:
        w.writerow([r['id'], r['resource_id'], r['seq'], '拼接', r['stem'], n])
    for r in drop:
        w.writerow([r['id'], r['resource_id'], r['seq'], '出池', r['stem'], ''])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, n in join:
    c.execute('update questions set stem=? where id=?', (n, r['id']))
for r in drop:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('完成：改写 %d，出池 %d' % (len(join), len(drop)))
c.close()
