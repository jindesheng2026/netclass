# -*- coding: utf-8 -*-
"""B15 整段双遍全量 dry-run v2：单一副本标签，标签后点评/考点段保留。不改库。"""
import sqlite3, os, re, csv, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rows=[r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_B15子类拆分_{TODAY}.csv'),encoding='utf-8-sig')) if r['子类']=='整段双遍']
ids=[int(r['题目id']) for r in rows if r['题目id']]
COPYTAG=re.compile(r'【(解析|详解|解答)】')
KEEPTAG=re.compile(r'【(点睛|点评|考点)】')
CONCL=re.compile(r'故答案为|答案为|故选|答：|答:|∴|解：|解得|原式=')
FRAG=re.compile(r'[𝐴𝐵𝐶𝐷𝐸𝐹𝐺𝐻𝑎𝑏𝑐𝑥𝑦∠△≌∥]|í|ì|î|ï|£|�|Ä')
def ss(t):
    p=re.split(r'([。；;！？!?\n．.])',t or ''); out=[]
    for k in range(0,len(p)-1,2):
        s=p[k].strip()
        if s: out.append(s)
    return out

def plan(ana):
    tags=[m.start() for m in COPYTAG.finditer(ana)]
    if len(tags)!=1: return None,f'副本标签{len(tags)}处'
    i=tags[0]; head,dup=ana[:i].rstrip(),ana[i+len(COPYTAG.match(ana,i).group(0)):].rstrip()
    sa,sb=set(ss(head)),set(ss(dup))
    if not sa or not sb: return None,'句子空'
    ov=len(sa&sb)/len(sb)
    if ov<0.6: return None,f'重合{ov:.0%}'
    # dup 中保留点睛/点评/考点段
    km=KEEPTAG.search(dup)
    keep_tail=dup[km.start():] if km else ''
    if len(head)<30: return None,'前半过短'
    if not CONCL.search(head): return None,'前半缺结论'
    hs=[s for s in ss(head) if FRAG.search(s) and len(re.findall(r'[A-Za-z0-9]',s))/max(1,len(s))<0.5]
    if hs: return None,'前半碎片'
    new=head if not keep_tail else head+'\n'+keep_tail
    return new,'可写'

out=[]; stat=collections.Counter()
for qid in ids:
    q=con.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()
    ana=q['analysis'] or ''
    new,why=plan(ana); stat[why]+=1
    out.append([qid,why,len(ana),len(new) if new else 0,new[:280] if new else ''])
fp=os.path.join(EXP,f'_r105_B15双遍全量dry_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','判定','原长','新长','新文前280']); w.writerows(out)
print('总数',len(ids)); [print(k,v) for k,v in stat.items()]
print('->',fp); con.close()
