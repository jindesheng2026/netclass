# -*- coding: utf-8 -*-
"""B15 误伤复核：抽七年级在池 B15，定位重复句并初判类型，落 CSV 供逐条判读。不改库。"""
import sqlite3, os, re, csv, random, datetime
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
det=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
rows=[r for r in csv.DictReader(open(det,encoding='utf-8-sig')) if r['在池']=='是' and r['桶码']=='B15_解析句级重复']
ids=[int(r['题目id']) for r in rows]
random.seed(7); samp=random.sample(ids,30)
TAG=re.compile(r'^【(点评|分析|详解|答案|点睛|考点|解答)】')
def split_sents(t):
    parts=re.split(r'([。；;！？!?\n．.])', t or '')
    out=[]
    for k in range(0,len(parts)-1,2):
        s=parts[k].strip()
        if s: out.append(s)
    return out
out=[]
for qid in samp:
    q=con.execute("SELECT id,stem,analysis,answer,options FROM questions WHERE id=?",(qid,)).fetchone()
    ana=q['analysis'] or ''
    sents=split_sents(ana)
    from collections import Counter
    c=Counter(s for s in sents if len(s)>=16 and not TAG.match(s))
    dups=[(s,n) for s,n in c.items() if n>1]
    # 段数（按换行）
    paras=[p for p in ana.split('\n') if p.strip()]
    out.append([qid,len(paras),len(sents),len(dups),
                ' ‖ '.join(f'[{n}] {s[:60]}' for s,n in dups),
                ana[:400]])
fp=os.path.join(EXP,f'_r105_B15复核抽样_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','段数','句数','重复句数','重复句(次数/前60字)','解析全文前400字'])
    w.writerows(out)
print('抽样',len(out),'->',fp)
for r in out[:12]:
    print(r[0],'段',r[1],'句',r[2],'dup',r[3])
con.close()
