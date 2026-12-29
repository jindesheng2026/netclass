# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
kw=re.compile(r'【分析】|【解答】|【解析】|分析：|解答：|解：|故答案为|∵|∴|综上|由题意|由图可知|根据.*可知|原式=')
talk=re.compile(r'因为|所以|根据|可知|据此|法则|考察了|考查了|解析|分析|说明|理由|由于|于是|因此|可得|方法|思路|观察|比较|发现|判断|定义|性质|定理|公式|单位换算|计算法则')

def show(title, rows, n=10):
    print('==== %s 共 %d'%(title,len(rows)))
    for q,ans,ana in rows[:n]:
        print(' #%d rid%s [%s] ans[%d] ana[%d]'%(q['id'],q['resource_id'],q['qtype'],len(ans),len(ana)))
        print('  A:',repr(ans[:100]))
        if ana: print('  N:',repr(ana[:50]))

kw_ana=[]; kw_noana=[]; lo_noana=[]; lo_ana=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not (kw.search(ans) or len(ans)>=40): continue
    if kw.search(ans):
        (kw_ana if ana else kw_noana).append((q,ans,ana))
    else:
        (lo_ana if ana else lo_noana).append((q,ans,ana))

show('kw 且 ana非空',kw_ana)
show('kw 且 ana空',kw_noana)
show('long 且 ana空',lo_noana)
show('long 且 ana非空(对照)',lo_ana,8)
# long_only 中讲解词命中（真错配信号）
talk_hit=[x for x in lo_noana if talk.search(x[1])]
print('\nlong&ana空 中讲解词命中',len(talk_hit),'/',len(lo_noana))
for q,ans,ana in talk_hit[:10]:
    print(' #%d ans[%d]'%(q['id'],len(ans)),repr(ans[:90]))
db.close()
