# -*- coding: utf-8 -*-
import csv, os, sqlite3, re, collections
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_B21复核_20261216.csv'),encoding='utf-8-sig')) if r['在池']=='是' and r['判定']=='高置信可回填']
print('高置信',len(rows),'题型分布',collections.Counter(r['题型'] for r in rows))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
by=collections.defaultdict(list)
for r in rows: by[r['题型']].append(r)
for qt,rs in by.items():
    print('\n=== 题型',qt,' 共',len(rs))
    for r in rs[:5]:
        q=r['题目id']; d=con.execute("SELECT analysis,stem FROM questions WHERE id=?",(q,)).fetchone()
        print(f" #{q} 结论=[{r['抽结论']}] 题干={re.sub(r'\s+',' ',d['stem'] or '')[:30]}")
        print('   解析尾:',re.sub(r'\s+',' ',(d['analysis'] or '')[-70:]))
con.close()
