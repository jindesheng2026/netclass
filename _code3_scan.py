# -*- coding: utf-8 -*-
import sys, csv, re
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\答案数字被吞_候选_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # A) answer 以 # 开头
    a1 = c.execute("select count(*) from questions where pickable=1 and answer like '#%'").fetchone()[0]
    print('A) answer 以 # 开头:', a1)
    for r in c.execute("select id,seq,answer from questions where pickable=1 and answer like '#%' limit 15"):
        print('   #%s seq%s %r' % (r[0], r[1], (r[2] or '')[:40]))

    # B) answer 含单位但单位前无数字（厘米/米/度/° 前一个字符不是数字）
    b_pat = re.compile(u'(^|[^0-9\\.\\-²³⁰-⁹)])\\s*(厘米|公分|分米|毫米|平方米|平方厘米|°|度)$')
    rows = []
    tot = 0
    for r in c.execute("select id,resource_id,seq,answer,qtype from questions where pickable=1 and length(answer)>0 and length(answer)<=60"):
        ans = (r[3] or '').strip()
        tot += 1
        if b_pat.search(ans):
            rows.append(r)
    print('\nB) answer 短且以单位收尾、单位前无数字（候选 %d / 扫 %d）:' % (len(rows), tot))
    for r in rows[:20]:
        print('   #%s seq%s %s %r' % (r[0], r[2], r[4], (r[3] or '')[:40]))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题号', '卷ID', '题序', 'qtype', 'answer'])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[4], r[3]])
print('\n候选 → %s (%d 行)' % (OUT, len(rows)))
