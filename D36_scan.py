# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

# 解析叙述/点评词（讲解性，非答案值本身）
narr=re.compile(r'本题主要考查|本题考查|考查了|考察了|设计意图|因为|所以|根据|可知|据此|由于|于是|因此|可得|思路|方法|定义|性质|定理|公式|解析|分析|点评|说明理由|法则|计算法则|单位换算|由题意|由图可知|综上|∴|∵')
# 整段过程/解析引导头
lead=re.compile(r'^\s*(【分析】|【解答】|【解析】|分析：|解答：|解析：|解：)')
# 合法分步答案：编号(1)(2) 或 ①② 序列
step=re.compile(r'[（(]\s*\d\s*[)）]|①|②|③|④')

cand=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable,txt_bad,txt_reason FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not ans: continue
    narr_hit=bool(narr.search(ans)); lead_hit=bool(lead.match(ans))
    # 高置信：ana 空 且（叙述词命中 或 整段过程头）
    if not ana and (narr_hit or lead_hit):
        cand.append((q,ans,ana,narr_hit,lead_hit))

from collections import Counter
print('高置信候选',len(cand))
print('题型',Counter(x[0]['qtype'] for x in cand))
print('叙述词命中',sum(1 for x in cand if x[3]),'过程头',sum(1 for x in cand if x[4]))
print('已打txt_bad',sum(1 for x in cand if x[0]['txt_bad']))
# 长度分布
import statistics
print('ans长度中位',statistics.median(len(x[1]) for x in cand),'均长',int(statistics.mean(len(x[1]) for x in cand)))
print('\n--- 抽样 30 ---')
for q,ans,ana,nh,lh in cand[:30]:
    print('#%d rid%s [%s] len=%d 叙述=%d 过程头=%d'%(q['id'],q['resource_id'],q['qtype'],len(ans),nh,lh))
    print('  A:',repr(ans[:110]))
db.close()
