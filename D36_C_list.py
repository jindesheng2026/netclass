# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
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
cue=re.compile(r'【考点定位】|易错提示|【我的好方法】|思路分析|设计意图|方法点拨|【点拨】|【点睛】|解题技巧')
out=[]
for q in db.execute("SELECT q.*,r.name,r.path FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans or ana: continue
    if not (strong.search(ans) or lead.match(ans)): continue
    nimg=len(img.findall(ans)); txt=img.sub('',ans); val=shell.sub('',txt)
    if nimg>=1 and len(val)<=3: continue
    if len(val)<=2: continue
    if not (strong.search(ans) and not valnum.search(val)): continue
    if cue.search(ans): out.append(q)
print('C档',len(out))
for q in out:
    imgs=json.loads(q['images']) if q['images'] else []
    print('='*70)
    print(f"#{q['id']} rid{q['resource_id']} [{q['qtype']}] imgs={len(imgs)} 源存在={os.path.exists(q['path'] or '')}")
    print('  卷:',(q['name'] or '')[:50])
    print('  题:',re.sub(r'\s+',' ',(q['stem'] or '')[:100]))
    print('  答:',re.sub(r'\s+',' ',(q['answer'] or '')[:100]))
db.close()
