# -*- coding: utf-8 -*-
import csv, os, datetime, collections, sqlite3, re
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
TODAY=datetime.date.today().strftime('%Y%m%d')
dry=list(csv.DictReader(open(os.path.join(EXP,f'_r105_clean_all_dry_{TODAY}.csv'),encoding='utf-8-sig')))
pool={r['题目id']:r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_全学科在池病害清单_{TODAY}.csv'),encoding='utf-8-sig'))}
bak={x[0] for x in sqlite3.connect(os.path.join(ROOT,'data','app.db')).execute("SELECT DISTINCT id FROM _r99_bak")}

todo=[r for r in dry if r['判定']!='可写']
done=[r for r in dry if r['判定']=='可写']
# 判定->处置建议
SUG={
 'hold残留':'回源整段复核：引流/页脚行剥不净，按原卷重切',
 '误报(无强引流)':'回源先复核语境：多为正常题干用词，判保留或剔除误判桶标',
 '新文残留':'回源：剥除后仍残留引流空标签/词，按原卷重切',
 '碎片错配':'转人工：解析双段错配或公式碎片，不可自动修',
 'IMG断头':'回源：图标记断头，核媒体图并重挂',
 '缺结论':'回源：解析缺结论，对照原卷补结论',
 '过短':'回源：解析过短，对照原卷补全',
 '删空':'回源：剥离后题干删空，核原卷',
 'IMG断头x':'',
}
out=os.path.join(EXP,f'_r105_clean未写并入回源_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','学科','桶码','判定原因','处置建议','资源id','seq','题型','题干摘要'])
    for r in todo:
        p=pool.get(r['题目id'],{})
        w.writerow([r['题目id'],r['学科'],r['桶码'],r['判定'],SUG.get(r['判定'],'回源复核'),
                    p.get('资源id',''),p.get('seq',''),p.get('题型',''),p.get('题干摘要','')])
print('非可写并入回源',len(todo),'->',out)
print('判定分布',dict(collections.Counter(r['判定'] for r in todo)))
print('分学科',dict(collections.Counter(r['学科'] for r in todo)))
print('分桶',dict(collections.Counter(r['桶码'] for r in todo)))
print('已写可写',len(done),'bak累计',len(bak))
