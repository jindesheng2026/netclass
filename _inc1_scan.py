# -*- coding: utf-8 -*-
import sys, csv, collections
sys.path.insert(0, r'E:\jin\netclass')
import db

OUTA = r'E:\jin\netclass\data\export\题干缺小问_候选_20261214.csv'
OUTB = r'E:\jin\netclass\data\export\同卷seq重复_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 族 A：题干只到「材料：…」，小问与「解：」整段落到 analysis
    rows = c.execute("""select id,resource_id,seq,qtype,stem,analysis from questions
                        where pickable=1
                          and (stem like '%材料%' or stem like '%阅读下列%' or stem like '%再解答%')
                          and stem not like '%(1)%' and stem not like '%（1）%'
                          and stem not like '%①%'
                          and (analysis like '%请你解下列问题%' or analysis like '%解决下列问题%'
                               or analysis like '%解答下列问题%' or analysis like '%(1)%'
                               or analysis like '%（1）%')
                     """).fetchall()
    print('族A（题干缺小问、analysis 里有）:', len(rows))
    hit = []
    for r in rows:
        st = (r[4] or '')
        an = (r[5] or '')
        # 收窄：stem 短（≤120 字）且 analysis 里出现「请你/解决/解答…下列问题」
        if len(st) <= 120 and (u'请你解下列问题' in an or u'解决下列问题' in an or u'解答下列问题' in an):
            hit.append(r)
    print('族A 收窄后:', len(hit))
    for r in hit[:12]:
        print('   #%s seq%s stem=%r' % (r[0], r[2], (r[4] or '').replace('\n', ' ⏎ ')[:70]))

    # 族 B：同卷同 seq 多条
    dup = c.execute("""select resource_id,seq,qtype,count(*) as n from questions
                       where pickable=1 group by resource_id,seq having n>1""").fetchall()
    vols = len({d[0] for d in dup})
    print('\n族B 同卷同seq 多条:', len(dup), '组，涉及卷', vols)

with open(OUTA, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题号', '卷ID', '题序', 'qtype', 'stem', 'analysis前120'])
    for r in hit:
        w.writerow([r[0], r[1], r[2], r[3], (r[4] or '').replace('\n', ' '), (r[5] or '').replace('\n', ' ')[:120]])
print('族A 清单 →', OUTA, len(hit))

with open(OUTB, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['卷ID', '题序', 'qtype', '同seq条数'])
    for d in dup:
        w.writerow([d[0], d[1], d[2], d[3]])
print('族B 清单 →', OUTB, len(dup))
