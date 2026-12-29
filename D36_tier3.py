# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
from collections import Counter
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
# C档: 点拨/考点/易错提示串入
cue=re.compile(r'【考点定位】|易错提示|【我的好方法】|思路分析|设计意图|方法点拨|【点拨】|【点睛】|解题技巧|【解析】\s*本题')
# B档: 作图/涂色/连线/分类, 答案图或短操作提示
opstem=re.compile(r'画|涂色|涂一涂|连线|连一连|分一分|分一分|描|连线|转盘|格子|方格|图形|规律|排列|镜子|倒影|对称')
B={'rows':[]}; C={'rows':[]}; A={'rows':[]}
for q in db.execute("SELECT * FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans or ana: continue
    if not (strong.search(ans) or lead.match(ans)): continue
    nimg=len(img.findall(ans)); txt=img.sub('',ans); val=shell.sub('',txt)
    if nimg>=1 and len(val)<=3: continue
    if len(val)<=2: continue
    if not (strong.search(ans) and not valnum.search(val)): continue
    imgs=json.loads(q['images']) if q['images'] else []
    if cue.search(ans):
        C['rows'].append(q); continue
    if imgs and opstem.search(q['stem'] or ''):
        B['rows'].append(q); continue
    A['rows'].append(q)
for name,d in (('A 合法结论/简答',A),('B 操作题图答案',B),('C 点拨考点串入',C)):
    rows=d['rows']
    print('='*60); print(name,len(rows),'qtype',dict(Counter(x['qtype'] for x in rows)),'rid',len(set(x['resource_id'] for x in rows)))
    for q in rows[:8]:
        a=re.sub(r'\s+',' ',(q['answer'] or '')[:70])
        print('  #%d rid%s [%s]'%(q['id'],q['resource_id'],q['qtype']),a)
db.close()
