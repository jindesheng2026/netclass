# -*- coding: utf-8 -*-
r"""fix_band_frac.py —— 带分数塌陷（`2 9/100` 被抽成 `2 9 100`）

#1217790（卷 7474）原题：在 210%、2.101、2 9/100、2 1/11 里找最大数。
抽取后题干成了 `…2 、2 这四个数中… 9 100 1 11`，选项成了
["210%","2.101","2","2 9 100"] —— 第三项只剩整数部分，第四项两题混在一起。
答案印 C（对应只剩 `2` 的那项），正确应为 B。

处置：
  1) 单题 #1217790 重建选项与题干、答案改 B、补解析；
  2) 其余「选项形如 `数字 空格 数字 空格 数字`」的题，分子分母顺序已乱、无法自动重建，出池。
默认 dry-run。
"""
import sqlite3, re, json, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\带分数塌陷_20261205.csv'
APPLY = '--apply' in sys.argv
FIX_ID = 1217790

PAT = re.compile(r'^\d+ \d+ \d+$')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select id,resource_id,seq,stem,options,answer from questions "
                 "where pickable=1 and options is not null and options!='[]'").fetchall()
hit = []
for r in rows:
    opts = json.loads(r['options'])
    if any(PAT.match(o.strip()) for o in opts):
        hit.append(r)

other = [r for r in hit if r['id'] != FIX_ID]
print('带分数塌陷选项 %d 题 / %d 卷（其中 #%d 单独修）' % (len(hit), len(set(x['resource_id'] for x in hit)), FIX_ID))
from collections import Counter
print('科目', Counter(c.execute('select subject from resources where id=?', (r['resource_id'],)).fetchone()[0] for r in hit).most_common())
for r in other[:10]:
    print('  #%d 卷%d %s' % (r['id'], r['resource_id'], (r['options'] or '')[:70]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '题型', '选项', '答案', '题干'])
    for r in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], 'choice', (r['options'] or '')[:180],
                    r['answer'], (r['stem'] or '').replace('\n', ' / ')[:160]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

# 1) 单题重建
stem = ('在 210%、2.101、2又9/100、2又1/11 这四个数中，你认为最大的数是（　　）．')
opts = ['210%', '2.101', '2又9/100', '2又1/11']
ana = ('210%＝2.10，2又9/100＝2.09，2又1/11≈2.091，三者都小于 2.101，'
       '所以最大的数是 2.101，选 B．')
c.execute('update questions set stem=?, options=?, answer=?, analysis=? where id=?',
          (stem, json.dumps(opts, ensure_ascii=False), 'B', ana, FIX_ID))
# 2) 其余出池
n = 0
for r in other:
    n += c.execute('update questions set pickable=0 where id=?', (r['id'],)).rowcount
c.commit()
print('重建 #%d，出池 %d 题' % (FIX_ID, n))
print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('有效可出卷', c.execute('select count(*) from questions where pickable=1 and has_answer=1').fetchone()[0])
r = c.execute('select stem,options,answer from questions where id=?', (FIX_ID,)).fetchone()
print('--- 修后 ---'); print(r[0]); print(r[1], r[2])
c.close()
