# -*- coding: utf-8 -*-
r"""scan_stem_ans.py —— 题干中段混进整段答案/解析（D101 的中段变体）

原 D101 只看题干前 12 字。本脚本查任意位置出现解析标记、且不在开头的题：
  标记：【答案】【分析】【详解】【解答】【点睛】【点评】、故答案为、答案：
处置方案：在第一个标记处截断，保留前面的题目正文（截断后 >=10 字才写回）
默认 dry-run。
"""
import sqlite3, re, sys, csv, collections

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干混入解析_20261205.csv'
APPLY = '--apply' in sys.argv

MARK = re.compile(r'【(?:答案|分析|详解|解答|点睛|点评)】|故答案为\s*[:：]|答案\s*[:：]')
HEAD = re.compile(r'^\s*[【（(]?\s*(?:答案|分析|详解|解答|点睛|点评)')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

hit = []
for r in c.execute('select id,resource_id,seq,qtype,stem,answer,has_answer from questions where pickable=1'):
    s = r['stem'] or ''
    m = MARK.search(s)
    if not m:
        continue
    if m.start() < 12:      # 开头就是解析，D101 已覆盖
        continue
    hit.append((r, m.start()))

print('题干中段混入解析：%d 题' % len(hit))
vol = collections.Counter(x[0]['resource_id'] for x in hit)
print('涉及 %d 卷，最多的 8 卷：%s' % (len(vol), vol.most_common(8)))

# 样例
for r, pos in hit[:6]:
    print('  #%d 卷%d seq=%s 位置%d' % (r['id'], r['resource_id'], r['seq'], pos))
    print('     前80字: %r' % (r['stem'] or '')[:80])
    print('     截断后: %r' % (r['stem'] or '')[:pos].strip()[:80])

# 可自动修的：截断后 >= 10 字
fixable = [(r, pos) for r, pos in hit if len(re.sub(r'\s+', '', (r['stem'] or '')[:pos])) >= 10]
print('\n截断后仍 >=10 字（可自动修）：%d 题；其余 %d 题需人工/出池' % (len(fixable), len(hit) - len(fixable)))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '截断位置', '题干前100字', 'answer'])
    for r, pos in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], pos, (r['stem'] or '')[:100], r['answer']])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run，未改动。加 --apply 截断。')
    c.close()
    sys.exit()

n = 0
for r, pos in fixable:
    new = (r['stem'] or '')[:pos].strip()
    c.execute('update questions set stem=? where id=?', (new, r['id']))
    n += 1
c.commit()
print('已截断 %d 题' % n)
c.close()
