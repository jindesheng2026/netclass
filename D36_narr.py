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
img=re.compile(r'【IMG:[^\]]*】'); shell=re.compile(r'解：?|答：?|原式|如图|如下|所示|图中|画图|作图|连线|填补|统计图|根据题干分析可得|根据题意|分成|三角形|平移|红色|绿色|格|：|:|。|，|、|；|？|\s')
valnum=re.compile(r'[0-9A-Za-z＝=]')
peek=re.compile(r'本题主要考查|本题考查|设计意图|点评|考查了|考察了')
ans_tag=re.compile(r'答案：|答案:')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,answer,analysis,stem,pickable FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans or ana: continue
    if not (strong.search(ans) or lead.match(ans)): continue
    nimg=len(img.findall(ans)); txt=img.sub('',ans); val=shell.sub('',txt)
    if nimg>=1 or len(val)<=2 or valnum.search(val): continue
    rows.append((q,ans,val))
print('narr_noval',len(rows))
peek_rows=[x for x in rows if peek.search(x[1])]
tag_rows=[x for x in rows if ans_tag.search(x[1])]
print('点评/考点头',len(peek_rows),' 含答案：标签',len(tag_rows))
print('\n--- 点评头抽样 ---')
for q,ans,val in peek_rows[:15]:
    print(' #%d rid%s [%s]'%(q['id'],q['resource_id'],q['qtype']))
    print('   S:',repr((q['stem'] or '')[:70]))
    print('   A:',repr(ans[:110]))
print('\n--- 答案标签尾抽样 ---')
for q,ans,val in tag_rows[:15]:
    print(' #%d rid%s [%s]'%(q['id'],q['resource_id'],q['qtype']))
    print('   A:',repr(ans[:110]))
db.close()
