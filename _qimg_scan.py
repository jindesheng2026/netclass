# -*- coding: utf-8 -*-
"""扫描：题干说「如图/折叠/所示」但 stem 无 IMG、images 空"""
import sys, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\图片丢失_同族_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    a = c.execute("""select id,resource_id,seq,qtype,stem,answer from questions where pickable=1
                     and (stem like '%如图%' or stem like '%图中%' or stem like '%下图%' or stem like '%所示%'
                          or stem like '%将纸片%' or stem like '%折叠%')
                     and stem not like '%【IMG:%' and images='[]'""").fetchall()
    print('A 题干指图但无图:', len(a))
    # 再排除纯文字可解的（含「如图所示」但答案能纯文字推）
    b = c.execute("""select count(*) from questions where pickable=1 and images='[]'
                     and (stem like '%折叠%' or stem like '%将纸片%')""").fetchone()[0]
    print('  其中折叠/纸片题:', b)

    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题号', '卷ID', '题序', 'qtype', '题干', '答案'])
        for r in a:
            w.writerow([r[0], r[1], r[2], r[3], (r[4] or '').replace('\n', ' ')[:120], (r[5] or '').replace('\n', '；')[:50]])
    print('清单 →', OUT)
