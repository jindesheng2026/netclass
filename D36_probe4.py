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
shell=re.compile(r'解：?|答：?|如图|如下|所示|图中|画图|作图|连线|填补|统计图|根据题干分析可得|根据题意|分成|三角形|平移|红色|绿色|格|：|:|。|，|、|；|？|\s|【IMG:[^\]]*】')
s1=[]; s2=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans or ana: continue
    if not (strong.search(ans) or lead.match(ans)): continue
    val=shell.sub('',ans)
    if len(val)<=2: continue  # 壳归 shell 档
    if strong.search(ans): s1.append((q,ans,val))
    else: s2.append((q,ans,val))
print('强叙述段',len(s1),' 其余',len(s2))
for title,rows in [('N1 强叙述',s1),('N2 其余',s2)]:
    print('\n====',title)
    for q,ans,val in rows[:18]:
        print(' #%d rid%s [%s] val=%s'%(q['id'],q['resource_id'],q['qtype'],repr(val[:24])))
        print('   A:',repr(ans[:110]))
db.close()
