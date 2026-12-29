# -*- coding: utf-8 -*-
"""综合回源主清单 v2：合并 B06/B15 分级 + B14/B01/B16/B21/clean 复核结论 + B08/B13/B20 台账。
摘出: 可留/误报/图承载/已回填/clean误伤; 回源: 真断头/残留/串题/碎片。dry-run 不改库。
"""
import csv, os, sqlite3, collections, re
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); DB=os.path.join(ROOT,'data','app.db')
MEDIA=os.path.join(ROOT,'data','media'); TODAY='20261216'

def load(fn):
    p=os.path.join(EXP,fn)
    return list(csv.DictReader(open(p,encoding='utf-8-sig'))) if os.path.exists(p) else []

# 复核判定字典（同桶匹配，台账题本身在池）
b14={r['题目id']:r for r in load(f'_r105_B14复核_{TODAY}.csv')}
b01={r['题目id']:r for r in load(f'_r105_B01复核_{TODAY}.csv')}
b16={r['题目id']:r for r in load(f'_r105_B16复核_{TODAY}.csv')}
b21={r['题目id']:r for r in load(f'_r105_B21复核_{TODAY}.csv')}
clean={r['题目id']:r for r in load(f'_r105_clean复核_{TODAY}.csv')}
backfill={r['题目id'] for r in load(f'_r105_B21回填候选_{TODAY}.csv')}

con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rm={str(r['id']):(r['path'],r['name']) for r in con.execute("SELECT id,path,name FROM resources")}
pool={r['id'] for r in con.execute("""SELECT q.id FROM questions q JOIN resources r ON q.resource_id=r.id
    WHERE q.has_answer=1 AND q.pickable=1 AND q.is_final=1
    AND COALESCE(q.opts_bad,0)=0 AND r.dup_of IS NULL""")}
con.close()

GORDER={'七年级':0,'八年级':1,'九年级':2,'一年级':3,'二年级':4,'三年级':5,'四年级':6,'五年级':7,'六年级':8,'高一':9,'高二':10,'高三':11}
def gk(g): return GORDER.get(g,99)

rows=[]; drop=set(); log=collections.Counter()

def add(gbl,sub,rid,qid,seq,qt,bucket,act,detail,ans,stem):
    rows.append(dict(gbl=gbl,sub=sub,rid=rid,qid=qid,seq=seq,qt=qt,bucket=bucket,act=act,detail=detail,ans=ans,stem=stem))

# 1) B06/B15 分级（旧主清单口径）
b06=load(f'_r105_B06全库分级_{TODAY}.csv'); b15=load(f'_r105_B15全库分级_{TODAY}.csv')
for r in b06:
    if r['在池']!='是': continue
    g=r['分级']
    if g=='A可留池': continue
    act={'B回源':'回源·对照原卷重切/补全','B符号待辨':'回源·新运算符号辨真(⊗/★/*)','B引流转B04b':'转B04b·引流剥离复核'}.get(g,'出池候选')
    add(r['年级'],r['学科'],r['资源id'],r['题目id'],r['seq'],r['题型'],'B06',act,
        f"括号{r['括号拼件']}/符号{r['乱码数']}/�{r['FFFD数']}/待辨{r['符号待辨']}",r['答案'],r['题干摘要'])
for r in b15:
    if r['在池']!='是': continue
    cls=r['子类']
    if cls.startswith('整段双遍'): act='人工去重·前后两遍'
    elif cls.startswith('多句呼应'): act='待复核·多句重复'
    elif cls.startswith('碎片乱码'): act='并入B06·回源'
    else: continue
    add(r['年级'],r['学科'],r['资源id'],r['题目id'],r['seq'],r['题型'],'B15',act,f"重复句{r['重复句数']}",'',r['首重复句'])

# 2) B14 复核真断头全集（回库校验在池）；台账其余桶按复核覆盖
b14_truth={q for q,r in b14.items() if r['判定']=='真断头' and int(q) in pool}
ledger=load(f'_r105_在池病害总台账_新口径_{TODAY}.csv')
for r in ledger:
    q=r['题目id']; bcode=r['桶码'].split('_')[0]
    if q in backfill: log['B21已回填']+=1; continue
    if bcode in ('B06','B15'): continue  # 以分级 CSV 为准，剔除台账旧口径残留
    if bcode=='B14':
        if q in b14_truth:
            add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],'B14','回源·解析尾部IMG残串清理',b14[q]['原因'],'',r['摘要']); log['B14回源']+=1
        else: drop.add(q); log['B14摘出']+=1
        continue
    if bcode=='B01' and q in b01:
        v=b01[q]['判定']
        if v.startswith('真残缺'):
            add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],'B01','回源·题干真残缺',v,'',r['摘要']); log['B01回源']+=1
        else: drop.add(q); log['B01摘出']+=1
        continue
    if bcode=='B16' and q in b16:
        v=b16[q]['判定']
        if v=='图缺失回源':
            add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],'B16','回源·答案图缺失',v,'',r['摘要']); log['B16回源']+=1
        else: drop.add(q); log['B16摘出']+=1
        continue
    if bcode=='B21' and q in b21:
        v=b21[q]['判定']
        if v=='高置信可回填': drop.add(q); log['B21回填']+=1
        else: add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],'B21','回源·答案结论缺失/非填空',v,'',r['摘要']); log['B21回源']+=1
        continue
    if bcode in ('B04','B04b','B05') and q in clean:
        v=clean[q]['判定']
        if v.startswith('误伤'): drop.add(q); log['clean误伤']+=1
        elif v in ('hold残留','hold(叠字水印)','新文残留','IMG断头','缺结论'):
            add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],bcode,'回源·引流/页脚残留清理',v,'',r['摘要']); log['clean回源']+=1
        else: drop.add(q); log['clean其他']+=1
        continue
    # 未复核桶
    if bcode=='B08':
        add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],'B08','并入B06·选项碎片退化回源','cmap碎片退化','',r['摘要']); log['B08并入']+=1
    elif bcode=='B09':
        drop.add(q); log['B09摘出']+=1
    elif bcode in ('B13','B20'):
        add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],bcode,'回源·题段错位/串题讲义',r['分级/子类'],'',r['摘要']); log[bcode+'回源']+=1
    else:
        add(r['年级'],r['学科'],r['资源id'],q,r['seq'],r['题型'],bcode,'回源·待复核',r['分级/子类'],'',r['摘要']); log['其他']+=1

# 并入复核新发现、台账未收录的 B14 真断头
ledger_q={r['题目id'] for r in ledger}
for q in b14_truth:
    if q in ledger_q: continue
    rr=b14[q]
    add(rr['年级'],rr['学科'],rr['资源id'],q,rr['seq'],rr['题型'],'B14','回源·解析尾部IMG残串清理',rr['原因'],'',rr['题干摘要']); log['B14新增']+=1

# 去重
seen=set(); final=[]
for z in rows:
    if z['qid'] in seen: continue
    seen.add(z['qid']); final.append(z)
final.sort(key=lambda z:(gk(z['gbl']),z['sub'],z['rid'],z['seq'] or 0))
fp=os.path.join(EXP,f'_r105_跨年级回源主清单_v2_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['年级','学科','桶','处置动作','资源id','源卷路径','源卷名','题目id','seq','题型','明细','答案','题干/摘要'])
    for z in final:
        path,name=rm.get(z['rid'],('',''))
        w.writerow([z['gbl'],z['sub'],z['bucket'],z['act'],z['rid'],path,name,z['qid'],z['seq'],z['qt'],z['detail'],z['ans'],z['stem']])
print('->',fp,' 回源题',len(final),' 摘出',len(drop))
print('日志',dict(log))
c=collections.Counter((z['gbl'],z['bucket']) for z in final)
for k,n in sorted(c.items(),key=lambda kv:(gk(kv[0][0]),kv[0][1])): print(' ',k,n)
