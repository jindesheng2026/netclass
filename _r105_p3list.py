# -*- coding: utf-8 -*-
"""批次3 零散卷回源清单：按桶序 B06→B21→B16→B08→B14→B04→B20 排优先级，20卷一组分批。不改库。"""
import sqlite3, os, re, csv, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
det=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
PRI={'B06':1,'B21':2,'B16':3,'B08':4,'B14':5,'B04':6,'B20':7}
def pri(b):
    k=b.split('_')[0]; return PRI.get(k,8)
rows=[r for r in csv.DictReader(open(det,encoding='utf-8-sig')) if r['在池']=='是']
# 零散 rid 集合
low=set(int(r['rid']) for r in csv.DictReader(open(os.path.join(EXP,f'_r105_P2零散卷分片_{TODAY}.csv'),encoding='utf-8-sig')))
items=[]
for r in rows:
    rid=int(r['资源id'])
    if rid in low:
        res=con.execute("SELECT path,name FROM resources WHERE id=?",(rid,)).fetchone()
        items.append({'pri':pri(r['桶码']),'rid':rid,'qid':int(r['题目id']),'seq':r['seq'],
                      'qtype':r['题型'],'bucket':r['桶码'],'path':res['path'] if res else '',
                      'stem':r['题干摘要']})
items.sort(key=lambda x:(x['pri'],x['rid'],x['seq']))
# 分批：每批 20 卷
byrid=collections.OrderedDict()
for it in items: byrid.setdefault(it['rid'],[]).append(it)
rids=list(byrid.keys())
batches=[rids[i:i+20] for i in range(0,len(rids),20)]
print('零散卷',len(rids),'题',len(items),'分批',len(batches))
bc=collections.Counter(x['bucket'].split('_')[0] for x in items)
print('桶序',dict(bc.most_common()))
fp=os.path.join(EXP,f'_r105_P2零散卷回源清单_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['批次','优先级','rid','题目id','seq','题型','桶码','源卷路径','题干摘要'])
    for bi,br in enumerate(batches,1):
        for rid in br:
            for it in byrid[rid]:
                w.writerow([bi,it['pri'],rid,it['qid'],it['seq'],it['qtype'],it['bucket'],it['path'],it['stem']])
print('->',fp)
con.close()
