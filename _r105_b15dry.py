# -*- coding: utf-8 -*-
"""整段双遍 dry-run：保留首段副本前，剥离后段；校验结论完整、非空。不改库。"""
import sqlite3, os, re, csv, datetime, random
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rows=[r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_B15子类拆分_{TODAY}.csv'),encoding='utf-8-sig')) if r['子类']=='整段双遍']
ids=[int(r['题目id']) for r in rows if r['题目id']]
random.seed(11); samp=random.sample(ids,min(12,len(ids)))
def sents(t):
    p=re.split(r'([。；;！？!?\n．.])',t or ''); out=[]
    for k in range(0,len(p)-1,2):
        s=p[k].strip()
        if s: out.append(s)
    return out
def strip_dup(ana):
    parts=re.split(r'【(?:解析|详解|解答)】',ana)
    if len(parts)<2: return ana,None
    a,b=parts[0],parts[-1]
    sa,sb=set(sents(a)),set(sents(b))
    if sa and sb and len(sb&sa)/len(sb)>=0.75 and len(b)>=len(a)*0.5:
        # 副本起点 = 第二个【解析/详解/解答】标签；保留 a 段
        tags=[m.start() for m in re.finditer(r'【(?:解析|详解|解答)】',ana)]
        if len(tags)>=2:
            return ana[:tags[1]].rstrip(), ana[tags[1]:]
    return ana,None
fp=os.path.join(EXP,f'_r105_B15双遍dry_{TODAY}.csv')
out=[]
for qid in samp:
    q=con.execute("SELECT id,analysis,answer FROM questions WHERE id=?",(qid,)).fetchone()
    new,dup=strip_dup(q['analysis'] or '')
    out.append([qid,len(q['analysis'] or ''),len(new),'有结论' if re.search(r'故答案为|答案为|故选|解：|∴',new) else '缺结论',new[:300],(dup or '')[:120]])
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','原长','新长','结论','新文前300','剥离副本前120'])
    w.writerows(out)
for r in out: print(r[0],'原',r[1],'新',r[2],r[3])
print('->',fp)
con.close()
