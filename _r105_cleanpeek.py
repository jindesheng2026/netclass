# -*- coding: utf-8 -*-
import csv, os, sqlite3, re
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_在池病害总台账_新口径_20261216.csv'),encoding='utf-8-sig')) if r['年级']=='七年级' and r['桶码'] in ('B04_题干水印广告','B04b_解析引流尾行','B05_页脚卷名')]
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
STRONG=re.compile(r'微信|QQ|www\.|\.com|\.cn|资料|资讯|加微|扫码|王老师|政策|第\s*\d+\s*页|同步课程|同步资料|升学|密封线|装订线|更多')
by={}
for r in rows: by.setdefault(r['桶码'],[]).append(r)
for b,rs in by.items():
    print('\n===',b,' 共',len(rs))
    hit=0
    for r in rs[:12]:
        d=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(r['题目id'],)).fetchone()
        t=(d['stem'] or '') if b=='B04_题干水印广告' else (d['analysis'] or '')
        m=STRONG.search(t or '')
        if m: hit+=1
        print(f" #{r['题目id']} 强词={m.group(0) if m else '-'}  尾={re.sub(r'\s+',' ',(t or '')[-50:])}")
con.close()
