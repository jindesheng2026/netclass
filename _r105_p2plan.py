# -*- coding: utf-8 -*-
"""P2 source 桶按 rid 聚卷分片：统计每卷题数、桶分布、题型，输出优先序清单。"""
import sqlite3, os, csv, datetime, re
from collections import defaultdict, Counter
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
SOURCE={'B04_题干水印广告','B06_乱码残文','B07_选项不足或空','B08_选项重复','B10_答案超选项',
        'B11_选择题答案非字母','B14_IMG标记断头','B16_答案整图','B17_无答案但解析有结论',
        'B20_悬空结尾','B21_答案为标签无结论'}
by_rid=defaultdict(list)
for r in csv.DictReader(open(DET,encoding='utf-8-sig')):
    if r['在池']=='是' and r['桶码'] in SOURCE:
        by_rid[int(r['资源id'])].append(r)
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
res={r['id']:(r['path'],r['name']) for r in con.execute("SELECT id,path,name FROM resources")}
rows=[]
for rid,lst in by_rid.items():
    buckets=Counter(x['桶码'] for x in lst)
    qtypes=Counter(x['题型'] for x in lst)
    path,name=res.get(rid,('',''))
    rows.append((rid,len(lst),';'.join(f'{k}:{v}' for k,v in buckets.items()),
                 ';'.join(f'{k}:{v}' for k,v in qtypes.items()),name or os.path.basename(path or '')))
rows.sort(key=lambda x:-x[1])
out=os.path.join(EXP,f'_r105_P2回源卷分片_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','题数','桶分布','题型分布','卷名'])
    for x in rows: w.writerow(x)
print('source 在池题', sum(x[1] for x in rows), '卷', len(rows))
print('≥11题卷', sum(1 for x in rows if x[1]>=11))
print('4-10题卷', sum(1 for x in rows if 4<=x[1]<=10))
print('1-3题卷', sum(1 for x in rows if x[1]<=3))
for x in rows[:15]: print(x[0],x[1],x[2][:60])
con.close(); print(out)
