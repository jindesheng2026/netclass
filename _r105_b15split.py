# -*- coding: utf-8 -*-
"""B15 子类拆分 dry-run：整段双遍 / 串题 / 碎片乱码 / 模板误伤 / 误报。不改库。"""
import sqlite3, os, re, csv, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
det=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
rows=[r for r in csv.DictReader(open(det,encoding='utf-8-sig')) if r['在池']=='是' and r['桶码']=='B15_解析句级重复']
ids=[int(r['题目id']) for r in rows]

TAG=re.compile(r'【(点评|分析|详解|答案|点睛|考点|解答|解析)】')
IMG=re.compile(r'【IMG:')
FRAG=re.compile(r'[𝐴𝐵𝐶𝐷𝐸𝐹𝐺𝐻𝑎𝑏𝑐𝑥𝑦∠△≌∥]|í|ì|î|ï|£|�|Ä')
def sents(t):
    p=re.split(r'([。；;！？!?\n．.])',t or ''); out=[]
    for k in range(0,len(p)-1,2):
        s=p[k].strip()
        if s: out.append(s)
    return out

def classify(ana):
    if not ana or len(ana)<40: return '误报'
    S=sents(ana)
    # 双段：按【解析】/【详解】/【解答】第二处出现切
    parts=re.split(r'【(?:解析|详解|解答)】', ana)
    dup=0
    cnt=collections.Counter(s for s in S if len(s)>=16)
    dup=sum(n-1 for n in cnt.values() if n>1)
    if dup==0: return '误报'
    # 串题：解析后半出现新讲义标题/巩固训练/题号罗列
    if re.search(r'巩固训练|解题技巧提炼|题型[一二三四五六七八九]|解题方法|方法技巧|\d+．下列|\d+\.\s*下列', ana[len(ana)//2:]):
        return '串题讲义'
    # 碎片乱码：重复句中碎片符号占比高
    ds=[s for s,n in cnt.items() if n>1]
    frag=sum(1 for s in ds if FRAG.search(s) and len(re.findall(r'[A-Za-z0-9]',s))/max(1,len(s))<0.5)
    if frag>=max(1,len(ds)): return '碎片乱码'
    # 整段双遍：后段复制前段
    if len(parts)>=2:
        a,b=parts[0],parts[-1]
        sa,sb=set(sents(a)),set(sents(b))
        if sa and sb and len(sb&sa)/len(sb)>=0.75 and len(b)>=len(a)*0.5:
            return '整段双遍'
    return '模板误伤'

res=collections.defaultdict(list)
for qid in ids:
    q=con.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()
    res[classify(q['analysis'] or '')].append(qid)

for k in ['整段双遍','串题讲义','碎片乱码','模板误伤','误报']:
    print(k,len(res[k]))
fp=os.path.join(EXP,f'_r105_B15子类拆分_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['子类','题目id','数量'])
    for k,v in res.items():
        for q in v: w.writerow([k,q,''])
        w.writerow([k,'',len(v)])
print('->',fp)
con.close()
