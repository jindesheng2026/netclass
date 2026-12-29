# -*- coding: utf-8 -*-
"""B04/B04b/B05 clean 桶残留全库复核（dry-run）。
分级: 可写(单行尾行引流可剥离无残留) / hold(叠字水印/剥离不干净,回源) / 误伤(正常语境摘出)。
复用 _r105_clean_all 的 TRAIL/RESIDUAL/decide，补支付语境排除。16 进程。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections
import importlib.util
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
spec=importlib.util.spec_from_file_location('ca',os.path.join(ROOT,'_r105_clean_all.py'))
ca=importlib.util.module_from_spec(spec); spec.loader.exec_module(ca)
FALSE_CTX=re.compile(r'支付|零钱|手机|拍摄|短信|相机|微信零钱|钱包|支付宝|付款|收款')
DUP_WM=re.compile(r'(微|信|公|众|号|教|育|资|料|库|瑾|言)\1{2,}')
TRAIL_EXTRA=[
 re.compile(r'页\s*初中同步资料请加微信\s*\d*'),
 re.compile(r'初中同步资料请加微信\s*\d*'),
 re.compile(r'weixin\.jyeoo\.com[；;]?学号[：:]\s*\d*'),
 re.compile(r'政策、资讯、学校信息，和试卷资料，可以加王老师微信[：:]\s*\w+'),
 re.compile(r'更多小学初中资料联系微信[：:]\s*\d*'),
]
def clean_lines2(text):
    out,hold=[],[]
    for line in (text or '').split('\n'):
        nl=line
        for p in ca.TRAIL: nl=p.sub(' ',nl)
        for p in TRAIL_EXTRA: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if ca.RESIDUAL.search(nl): hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': continue
        out.append(nl)
    res='\n'.join(out); res=re.sub(r'\n{3,}','\n\n',res)
    return res,hold

def decide2(rec):
    qid,subj,bucket,fld,old=rec
    if not ca.STRONG.search(old or ''): return qid,subj,bucket,'误伤(无强引流)',old,old
    if FALSE_CTX.search(old or '') and not DUP_WM.search(old or ''): return qid,subj,bucket,'误伤(正常语境)',old,old
    new,hold=clean_lines2(old)
    if DUP_WM.search(old or ''): return qid,subj,bucket,'hold(叠字水印)',old,new
    if hold: return qid,subj,bucket,'hold残留',old,new
    if new==(old or '').strip(): return qid,subj,bucket,'unhit',old,new
    if ca.LEAK.search(new): return qid,subj,bucket,'新文残留',old,new
    if fld=='analysis':
        if len(re.sub(r'\s','',new))<20: return qid,subj,bucket,'过短',old,new
        if not ca.CONCL.search(new): return qid,subj,bucket,'缺结论',old,new
        if not ca.img_closed(new): return qid,subj,bucket,'IMG断头',old,new
    else:
        if len(re.sub(r'\s|【IMG:[^】]*】','',new))<6: return qid,subj,bucket,'删空',old,new
        if not ca.img_closed(new): return qid,subj,bucket,'IMG断头',old,new
    return qid,subj,bucket,'可写',old,new

def load():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    pool=list(csv.DictReader(open(os.path.join(EXP,f'_r105_在池病害总台账_新口径_{TODAY}.csv'),encoding='utf-8-sig')))
    recs=[]
    for r in pool:
        b=r['桶码'].split('_')[0]
        if b not in ('B04','B05','B04b'): continue
        qid=int(r['题目id'])
        fld='analysis' if b=='B04b' else 'stem'
        row=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        recs.append((qid,r['学科'],b,fld,row[fld] or ''))
    con.close(); return recs

def _w(ch): return [decide2(x) for x in ch]

def main():
    recs=load(); print('候选',len(recs))
    nproc=min(16,mp.cpu_count()); chunks=[recs[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    stat=collections.Counter(x[3] for x in res)
    print('判定',dict(stat))
    fp=os.path.join(EXP,f'_r105_clean复核_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题目id','学科','桶码','判定','旧值前80','新值前80'])
        for q,s,b,v,o,n in res: w.writerow([q,s,b,v,re.sub(r'\s+',' ',o)[:80],re.sub(r'\s+',' ',n)[:80]])
    print('->',fp)
    print('可写',sum(1 for x in res if x[3]=='可写'))

if __name__=='__main__': main()
