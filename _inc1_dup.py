# -*- coding: utf-8 -*-
import sys, csv, collections, json
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\同卷seq重复_分类_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    dup = c.execute("""select resource_id,seq,count(*) n from questions
                       where pickable=1 group by resource_id,seq having n>1""").fetchall()
    same_stem, diff_stem = 0, 0
    rows = []
    for rid, seq, n in dup:
        qs = c.execute("select id,stem,answer,analysis from questions where pickable=1 and resource_id=? and seq=? order by id",
                       (rid, seq)).fetchall()
        stems = set((q[1] or '').strip() for q in qs)
        kind = '同类同文' if len(stems) == 1 else ('同类异文' if n == 2 else '多条异文')
        if len(stems) == 1:
            same_stem += 1
        else:
            diff_stem += 1
        rows.append([rid, seq, n, kind, ';'.join(str(q[0]) for q in qs), (qs[0][1] or '').replace('\n', ' ')[:70]])
    print('同seq 组 %d：同文 %d / 异文 %d' % (len(dup), same_stem, diff_stem))
    cc = collections.Counter(r[3] for r in rows)
    print(dict(cc))

    # 异文组 抽样
    print('\n异文组抽样：')
    seen = set()
    k = 0
    for r in rows:
        if r[3] == '同类同文':
            continue
        if r[0] in seen:
            continue
        seen.add(r[0])
        qs = c.execute("select id,stem from questions where pickable=1 and resource_id=? and seq=? order by id",
                       (r[0], r[1])).fetchall()
        for q in qs:
            print('   rid%s seq%s #%s %r' % (r[0], r[1], q[0], (q[1] or '').replace('\n', ' ⏎ ')[:80]))
        k += 1
        if k >= 6:
            break

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['卷ID', '题序', '条数', '类别', '题号', '首条stem前70'])
    w.writerows(rows)
print('清单 →', OUT, len(rows))
