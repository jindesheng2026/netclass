# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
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
tiers={'img_only':[], 'shell':[], 'narr_noval':[], 'legal':[]}
for q in db.execute("SELECT id,resource_id,qtype,answer,analysis,pickable FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans or ana: continue
    if not (strong.search(ans) or lead.match(ans)): continue
    nimg=len(img.findall(ans)); txt=img.sub('',ans); val=shell.sub('',txt)
    if nimg>=1 and len(val)<=3:
        tiers['img_only'].append((q,ans,nimg,val)); continue
    if len(val)<=2:
        tiers['shell'].append((q,ans,nimg,val)); continue
    if strong.search(ans) and not valnum.search(val):
        tiers['narr_noval'].append((q,ans,nimg,val)); continue
    tiers['legal'].append((q,ans,nimg,val))
for k,v in tiers.items():
    from collections import Counter
    print('%-12s %d 题型%s'%(k,len(v),dict(Counter(x[0]['qtype'] for x in v))))
for k in ('shell','narr_noval','img_only'):
    print('\n====',k)
    for q,ans,nimg,val in tiers[k][:10]:
        print(' #%d rid%s [%s] img=%d val=%s'%(q['id'],q['resource_id'],q['qtype'],nimg,repr(val[:22])))
        print('   A:',repr(ans[:100]))
db.close()
