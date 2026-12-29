# -*- coding: utf-8 -*-
"""跨学科汇总：合并所有 _r105_*_病害汇总_*.csv，出全学科总表 + 在池病害清单。不改库。"""
import sqlite3, os, re, csv, datetime, glob, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
# 题量/在池底数
base={}
for (st,su,n) in con.execute("SELECT r.stage,r.subject,COUNT(q.id) FROM questions q JOIN resources r ON q.resource_id=r.id GROUP BY 1,2"):
    pool=con.execute("SELECT COUNT(*) FROM questions q JOIN resources r ON q.resource_id=r.id WHERE r.stage=? AND r.subject=? AND q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND COALESCE(q.opts_bad,0)=0",(st,su)).fetchone()[0]
    base[(st,su)]=(n,pool)

files=sorted(glob.glob(os.path.join(EXP,f'_r105_*病害汇总_{TODAY}.csv')))
rows_out=[]; pool_items=[]
GTAG={'G7':'初中数学(七)','G8':'初中数学(八)','G9':'初中数学(九)'}
for fp in files:
    base_name=os.path.basename(fp)
    gtag=base_name[6:8] if base_name[6:8] in ('G7','G8','G9') else None
    if gtag:
        st,su=('初中','数学'); disp=GTAG[gtag]
        tag=gtag
    else:
        tag=base_name.replace(f'_r105_','').replace(f'_病害汇总_{TODAY}.csv','')
        m=re.match(r'(.+?)_(.+)$',tag); st,su=(m.group(1),m.group(2)) if m else (tag,'?'); disp=f'{st}{su}'
    n,pool=base.get((st,su),(0,0))
    tot_hit=0; pool_hit=0; buckets=[]
    rd=csv.DictReader(open(fp,encoding='utf-8-sig'))
    if '命中题数' not in (rd.fieldnames or []): continue
    for r in rd:
        hit=int(r['命中题数']); np=int(r['其中在池']); tot_hit+=hit; pool_hit+=np
        if np>0: buckets.append(f"{r['桶码'].split('_')[0]}:{np}")
    rows_out.append([disp,n,pool,tot_hit,pool_hit,';'.join(buckets)])
    # 在池病害明细
    det=fp.replace('汇总','明细')
    if os.path.exists(det):
        for r in csv.DictReader(open(det,encoding='utf-8-sig')):
            if r['在池']=='是':
                pool_items.append([disp,r['题目id'],r['资源id'],r['seq'],r['题型'],r['桶码'],r['动作'],r['题干摘要']])

fp1=os.path.join(EXP,f'_r105_全学科病害总表_{TODAY}.csv')
with open(fp1,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['学科','题量','在池底数','命中题数','在池病害','在池分桶'])
    for r in sorted(rows_out,key=lambda x:-x[4]): w.writerow(r)
fp2=os.path.join(EXP,f'_r105_全学科在池病害清单_{TODAY}.csv')
with open(fp2,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['学科','题目id','资源id','seq','题型','桶码','动作','题干摘要']); w.writerows(pool_items)
print('学科数',len(rows_out),'在池病害题',len(pool_items))
for r in sorted(rows_out,key=lambda x:-x[4]): print(r[0],'题',r[1],'在池',r[2],'命中',r[3],'在池病害',r[4],r[5])
print('->',fp1); print('->',fp2); con.close()
