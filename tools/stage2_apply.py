# -*- coding: utf-8 -*-
r"""stage2_apply.py —— 选项错乱的 choice/multi 单题剔除
用法: python tools\stage2_apply.py [--apply]
"""
import sqlite3, json, sys, collections, csv

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
OUT = r'E:\jin\netclass\data\export\选项异常剔除_20261205.csv'

c = sqlite3.connect(DB)
BLOCKED = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
res = {rid: (s or '', n or '') for rid, s, n in c.execute("select id, subject, name from resources")}

kill, keep_img = [], 0
for qid, rid, seq, qt, stem, opts, ans in c.execute(
        "select id, resource_id, seq, qtype, stem, options, answer from questions where pickable=1"):
    if rid in BLOCKED or qt not in ('choice', 'multi'):
        continue
    try:
        ne = [str(x) for x in json.loads(opts or '[]') if str(x).strip()]
    except Exception:
        ne = []
    if 2 <= len(ne) <= 5:
        continue
    if '【IMG:' in (stem or '') and not ne:
        keep_img += 1           # 图形选项题：图在题干里，合法
        continue
    kill.append((qid, rid, seq, qt, len(ne), (stem or '')[:70].replace('\n', ' '),
                 ' ; '.join(x[:28] for x in ne[:8])))

print('剔除候选 %d 题，其中图形选项题放行 %d 题' % (len(kill), keep_img))
cnt = collections.Counter(r[1] for r in kill)
print('涉及 %d 卷，top5: %s' % (len(cnt), cnt.most_common(5)))
print('选项数分布:', collections.Counter(r[4] for r in kill).most_common())
print('\n前 10 例:')
for r in kill[:10]:
    print('  #%d 卷%d seq%d %s opts=%d | %s' % (r[0], r[1], r[2], r[3], r[4], r[5]))
    print('     %s' % r[6])

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '题型', '选项数', '题干头', '选项内容'])
    w.writerows(kill)
print('\n清单:', OUT)

if APPLY:
    c.execute("update questions set options=? where id=1198471",
              (json.dumps([' ', ' ', ' ', ' '], ensure_ascii=False),))
    c.executemany("update questions set pickable=0 where id=?", [(r[0],) for r in kill])
    c.commit()
    n = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('已剔除 %d 题，池内剩余 %d 题' % (len(kill), n))
else:
    print('[dry run] 加 --apply 执行')
c.close()
