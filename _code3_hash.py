# -*- coding: utf-8 -*-
import sys, re, collections, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select id,resource_id,seq,qtype,answer,q.pickable,q.has_answer,length(stem) "
                     "from questions q where pickable=1 and answer like '#%'").fetchall()
    print('总数', len(rows))
    c1 = collections.Counter()
    only_hash = []
    tails = []
    for r in rows:
        a = (r[4] or '').strip()
        nh = len(a) - len(a.lstrip('#'))
        rest = a.lstrip('#').strip()
        c1['hash数=%d' % nh] += 1
        if not rest:
            only_hash.append(r)
        else:
            tails.append((r, nh, rest))
    print('\n形态 count:', dict(c1))
    print('\n整条只有 # 的:', len(only_hash))
    for r in only_hash[:12]:
        print('   #%s seq%s %s stemlen=%s' % (r[0], r[2], r[3], r[7]))
    print('\n# 后还有内容的:', len(tails))
    for r, nh, rest in tails[:18]:
        print('   #%s seq%s %s  %r → %r' % (r[0], r[2], r[3], (r[4] or '')[:20], rest[:30]))

    # 只有 # 的那批，看 analysis 里有没有答案
    print('\n== 只有 # 的题，analysis 前 60 字 ==')
    for r in only_hash[:12]:
        an = c.execute('select analysis from questions where id=?', (r[0],)).fetchone()[0] or ''
        print('   #%s anl=%r' % (r[0], an[:60].replace('\n', ' ')))

with open(r'E:\jin\netclass\data\export\答案井号前缀_570_20261214.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题号', '卷ID', '题序', 'qtype', 'answer', '剥后'])
    for r in rows:
        a = (r[4] or '').strip()
        w.writerow([r[0], r[1], r[2], r[3], a, a.lstrip('#').strip()])
print('\n清单已出')
