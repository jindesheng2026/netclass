# -*- coding: utf-8 -*-
"""全学科 clean 桶高置信自动修 dry/run。候选 B05(题干页脚)/B04(题干引流)/B04b(解析尾行引流)。
B13/B15 转人工不写。排除 _r99_bak 已写。16 进程 dry 判可写；写库单进程串行。
用法: python _r105_clean_all.py dry | run --limit N
"""
import sqlite3, os, csv, re, datetime, argparse, multiprocessing as mp, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
TRAIL=[
 re.compile(r'(初中同步资料|小学初中同步课程|小学初中资料|初中同步课程|同步资料|深圳中考升学资讯|政策、资讯)[^\n。；;]*?(微信|加微|微|QQ|王老师)[:：]?\s*[A-Za-z0-9]*'),
 re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'), re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'初中同步资料请加微信[:：]?\s*\d*'), re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
 re.compile(r'加微信[:：]?\s*\d*'), re.compile(r'加微[:：]?\s*\d*'),
 re.compile(r'微信[:：]?\s*[A-Za-z0-9]{5,}'), re.compile(r'QQ[:：]?\s*\d{5,}'),
 re.compile(r'第\s*\d+(?:\s*\d+)?\s*页\s*[，,]\s*共\s*\d+(?:\s*\d+)?\s*页[^\n。；;]*'),
 re.compile(r'(微信|加微|微|QQ|信)[:：]?\s*\d{5,}'), re.compile(r'密封线|装订线'),
 re.compile(r'日期[:：][^\n]*'), re.compile(r'用户[:：][^\n]*'), re.compile(r'邮箱[:：][^\n]*'), re.compile(r'学号[:：][^\n]*'),
]
RESIDUAL=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*[A-Za-z0-9]{5,}|第\s*\d+\s*页|QQ[:：]?\s*\d|(?<![0-9码脚])页(?![码面脚])|日期[:：]|用户[:：]|邮箱[:：]|学号[:：]|王老师|政策、资讯|模拟考试|本大题共|满分\s*\d+\s*分|选择题（本大题|解答题（本大题|解答題|压轴题型|巩固训练|解题技巧|题型[一二三四五六七八九\d]|讲义')
CONCL=re.compile(r'故答案为|答案为|故选|答：|答:|∴|解：|解得|原式=|综上|可得|= -?\d|=−?\d')
IMG=re.compile(r'【IMG:([^】]*)】')

def clean_lines(text):
    out,hold=[],[]
    for line in (text or '').split('\n'):
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESIDUAL.search(nl): hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': continue
        out.append(nl)
    res='\n'.join(out); res=re.sub(r'\n{3,}','\n\n',res)
    return res,hold

def img_closed(t):
    return t.count('【IMG:')==t.count('】')

STRONG=re.compile(r'微信[:：]?\s*[A-Za-z0-9]{5,}|QQ[:：]?\s*\d{5,}|www\.|\.com|\.cn|同步资料|同步课程|升学资讯|资料联系|加微|扫码|密封线|装订线|第\s*\d+\s*页\s*[，,]\s*共|更多[^\n]{0,10}资料')
LEAK=re.compile(r'微信|QQ|www\.|\.com|\.cn|资料|资讯|加微|扫码|王老师|政策、')
FALSE_CTX=re.compile(r'支付|条形码|手机|拍摄|短信|相机|微信零钱')
FRAG=re.compile(r'[𝐴𝐵𝐶𝐷𝐸𝐹𝐺𝐻𝑎𝑏𝑐𝑥𝑦∠△≌∥]|í|ì|î|ï|£|�|Ä')

def decide(rec):
    qid,subj,bucket,fld,old=rec
    if not STRONG.search(old or ''): return qid,subj,bucket,'误报(无强引流)',old,old
    new,hold=clean_lines(old)
    if hold: return qid,subj,bucket,'hold残留',old,new
    if new==(old or '').strip(): return qid,subj,bucket,'unhit',old,new
    if LEAK.search(new): return qid,subj,bucket,'新文残留',old,new
    if fld=='analysis':
        if len(re.sub(r'\s','',new))<20: return qid,subj,bucket,'过短',old,new
        if not CONCL.search(new): return qid,subj,bucket,'缺结论',old,new
        if not img_closed(new): return qid,subj,bucket,'IMG断头',old,new
        ss=[s for s in re.split(r'[。；;！？!?\n．.]',new) if FRAG.search(s) and len(re.findall(r'[A-Za-z0-9]',s))/max(1,len(s))<0.5]
        if ss: return qid,subj,bucket,'碎片错配',old,new
    else:
        if len(re.sub(r'\s|【IMG:[^】]*】','',new))<6: return qid,subj,bucket,'删空',old,new
        if not img_closed(new): return qid,subj,bucket,'IMG断头',old,new
        if FALSE_CTX.search(new): return qid,subj,bucket,'正常语境误报',old,new
    return qid,subj,bucket,'可写',old,new

def load():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    bak={r['id'] for r in con.execute("SELECT DISTINCT id FROM _r99_bak")}
    pool=list(csv.DictReader(open(os.path.join(EXP,f'_r105_全学科在池病害清单_{TODAY}.csv'),encoding='utf-8-sig')))
    recs=[]
    for r in pool:
        b=r['桶码'].split('_')[0]
        if b not in ('B04','B05','B04b'): continue
        qid=int(r['题目id'])
        if qid in bak: continue
        fld='analysis' if b=='B04b' else 'stem'
        row=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        recs.append((qid,r['学科'],b,fld,row[fld] or ''))
    con.close(); return recs

def _w(ch): return [decide(x) for x in ch]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('mode',nargs='?',default='dry'); ap.add_argument('--limit',type=int)
    a=ap.parse_args()
    recs=load()
    print('候选',len(recs))
    nproc=min(16,mp.cpu_count())
    chunks=[recs[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        parts=p.map(_w,chunks)
    res=[x for pp in parts for x in pp]
    stat=collections.Counter(x[3] for x in res)
    per=collections.Counter((x[1],x[2]) for x in res if x[3]=='可写')
    print('判定',dict(stat)); print('可写分桶',dict(per))
    fp=os.path.join(EXP,f'_r105_clean_all_dry_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题目id','学科','桶码','判定','旧值前80','新值前80'])
        for q,s,b,v,o,n in res: w.writerow([q,s,b,v,re.sub(r'\s+',' ',o)[:80],re.sub(r'\s+',' ',n)[:80]])
    todo=[x for x in res if x[3]=='可写']
    print('可写',len(todo),'->',fp)
    if a.mode!='run': return
    con=sqlite3.connect(DB); cur=con.cursor()
    ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    do=todo if a.limit is None else todo[:a.limit]
    for qid,s,b,v,o,n in do:
        fld='analysis' if b=='B04b' else 'stem'
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,fld,o,n,ts))
        cur.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(n,qid))
    con.commit()
    for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
        print(label,cur.execute(sql).fetchone()[0])
    con.close(); print('已写库',len(do),'题 ts',ts)

if __name__=='__main__': main()
