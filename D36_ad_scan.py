# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
# 文本层广告/机构词扫描
AD=re.compile(r'曹老师|教思考|传方法|提分快|提分|名师一对一|扫码|二维码|微信|公众号|电话|咨询热线|报名|辅导班|培训机构')
rows=c.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE stem LIKE '%曹老师%' OR stem LIKE '%教思考%' OR stem LIKE '%提分快%' OR stem LIKE '%传方法%' OR answer LIKE '%曹老师%' OR analysis LIKE '%曹老师%'").fetchall()
print('文本层命中广告词:',len(rows))
for r in rows[:20]:
    print(r['id'],'rid',r['resource_id'],'| stem:',(r['stem'] or '')[:50].replace('\n',' '))
# 27548 卷题图前缀分布
print('\n=== rid27548 题图前缀 ===')
imgs=c.execute("SELECT images FROM questions WHERE resource_id=27548 AND images<>''").fetchall()
from collections import Counter
pref=Counter()
for r in imgs:
    for m in re.findall(r'p\d+_([a-z0-9]+?)_',r['images'] or ''):
        pref[m[:3]]+=1
print('图前缀统计',dict(pref),'题数',len(imgs))
c.close()
