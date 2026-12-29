# -*- coding: utf-8 -*-
"""批次2：七年级在池病害按 rid 聚卷分片，高频卷(≥11题)评估，零散卷(1-3题)清单。不改库。"""
import sqlite3, os, re, csv, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
det=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
rows=[r for r in csv.DictReader(open(det,encoding='utf-8-sig')) if r['在池']=='是']
# rid -> 桶计数 + 题id
by=collections.defaultdict(lambda: {'buckets':collections.Counter(),'qids':[],'name':'','ext':''})
for r in rows:
    rid=int(r['资源id']); g=by[rid]
    g['buckets'][r['桶码']]+=1; g['qids'].append(int(r['题目id']))
for rid,g in by.items():
    res=con.execute("SELECT name,path,ext,parse_status,quality FROM resources WHERE id=?",(rid,)).fetchone()
    if res: g['name']=res['name'] or ''; g['ext']=res['ext'] or ''
# 分级
high=[(rid,len(g['qids']),g) for rid,g in by.items() if len(g['qids'])>=11]
mid=[(rid,len(g['qids']),g) for rid,g in by.items() if 4<=len(g['qids'])<=10]
low=[(rid,len(g['qids']),g) for rid,g in by.items() if len(g['qids'])<=3]
high.sort(key=lambda x:-x[1]); mid.sort(key=lambda x:-x[1]); low.sort(key=lambda x:x[1])
print('卷数',len(by),'高频≥11',len(high),'中频4-10',len(mid),'零散1-3',len(low))
print('高频题量',sum(n for _,n,_ in high),'中频',sum(n for _,n,_ in mid),'零散',sum(n for _,n,_ in low))
# 高频卷清单
fp=os.path.join(EXP,f'_r105_P2高频卷分片_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','病害题数','扩展名','桶分布','源卷名','题id列表'])
    for rid,n,g in high:
        w.writerow([rid,n,g['ext'],';'.join(f'{k}:{v}' for k,v in g['buckets'].most_common()),g['name'],';'.join(map(str,g['qids']))])
# 零散卷清单
fp2=os.path.join(EXP,f'_r105_P2零散卷分片_{TODAY}.csv')
with open(fp2,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','病害题数','扩展名','桶分布','源卷名','题id列表'])
    for rid,n,g in low:
        w.writerow([rid,n,g['ext'],';'.join(f'{k}:{v}' for k,v in g['buckets'].most_common()),g['name'],';'.join(map(str,g['qids']))])
print('高频->',fp); print('零散->',fp2)
print('\n高频TOP:')
for rid,n,g in high[:15]:
    print(rid,n,g['ext'],';'.join(f'{k.split("_")[0]}:{v}' for k,v in g['buckets'].most_common(3)))
con.close()
