# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
from collections import Counter, defaultdict
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
strong=re.compile(r'本题主要考查|本题考查|考查了|考察了|设计意图|因为|所以|根据|可知|据此|由于|于是|因此|可得|思路|方法|定义|性质|定理|公式|法则|计算法则|由题意|由图可知|点评|说明理由')
lead=re.compile(r'^\s*(【分析】|【解答】|【解析】|分析：|解答：|解析：|解：)')
img=re.compile(r'【IMG:[^\]]*】')
shell=re.compile(r'解：?|答：?|原式|如图|如下|所示|图中|画图|作图|连线|填补|统计图|根据题干分析可得|根据题意|分成|三角形|平移|红色|绿色|格|：|:|。|，|、|；|？|\s')
valnum=re.compile(r'[0-9A-Za-z＝=]')
ansmark=re.compile(r'答案[:：]|故选|所以为|即|等于|=|＝|分别为|是\s*[A-D]')

buckets={'shell':[],'narr_noval':[],'img_only':[]}
for q in db.execute("SELECT * FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans or ana: continue
    if not (strong.search(ans) or lead.match(ans)): continue
    nimg=len(img.findall(ans)); txt=img.sub('',ans); val=shell.sub('',txt)
    imgs=json.loads(q['images']) if q['images'] else []
    if nimg>=1 and len(val)<=3: b='img_only'
    elif len(val)<=2: b='shell'
    elif strong.search(ans) and not valnum.search(val): b='narr_noval'
    else: continue
    buckets[b].append((q,ans,nimg,val,imgs))

for b,rows in buckets.items():
    print('='*70); print(b,len(rows))
    withimg=sum(1 for _,_,_,_,im in rows if im)
    ridc=Counter(x[0]['resource_id'] for x in rows)
    print('  答案带images:',withimg,' 无图:',len(rows)-withimg,' 聚簇rid数:',len(ridc),' top rid:',ridc.most_common(5))
    if b=='narr_noval':
        hasmark=sum(1 for _,a,_,_,_ in rows if ansmark.search(a))
        print('  含答案标记(答案:/故选/=/即):',hasmark)
db.close()
