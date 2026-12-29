# -*- coding: utf-8 -*-
"""全库 B01 空题干复核（dry-run）。
题干去 IMG/空白后 <6 字：有存在的公式图承载 -> 图承载可留；无图或图缺失 -> 真残缺出池。16 进程。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); MEDIA=os.path.join(ROOT,'data','media')
TODAY=datetime.date.today().strftime('%Y%m%d')
IMG_TAG=re.compile(r'【IMG:([^】]*)】')

def check(x):
    qid,rid,seq,qt,stem,ha,pick,fin,opts_bad,dup,gbl,sub=x
    stem=stem or ''
    imgs=[im.strip() for im in IMG_TAG.findall(stem)]
    d=os.path.join(MEDIA,str(rid)); names=set(os.listdir(d)) if os.path.isdir(d) else set()
    miss=[im for im in imgs if im and im not in names]
    stem_clean=re.sub(r'\s|【IMG:[^】]*】','',stem)
    inpool=(ha==1 and pick==1 and fin==1 and opts_bad==0 and dup is None)
    if len(stem_clean)>=6:
        verdict='非空题干(误报)'
    elif imgs and not miss:
        verdict='图承载可留'
    elif miss:
        verdict='真残缺(图缺失)'
    else:
        verdict='真残缺(无图)'
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,gbl=gbl,sub=sub,inpool=inpool,
        verdict=verdict,nimg=len(imgs),nmiss=len(miss),stem_len=len(stem_clean),
        stem=re.sub(r'\s+',' ',stem)[:60])

def _w(ch): return [check(x) for x in ch]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    rows=con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.has_answer,q.pickable,q.is_final,
        COALESCE(q.opts_bad,0) opts_bad,r.dup_of,r.grade gbl,r.subject sub
        FROM questions q JOIN resources r ON q.resource_id=r.id""").fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['has_answer'],r['pickable'],
        r['is_final'],r['opts_bad'],r['dup_of'],r['gbl'],r['sub']) for r in rows]
    con.close()
    print('全库题量',len(data))
    nproc=min(16,mp.cpu_count()); chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    b01=[r for r in res if r['verdict']!='非空题干(误报)']
    print('疑似空题干(全库)',len(b01),' 在池',sum(1 for r in b01 if r['inpool']))
    fp=os.path.join(EXP,f'_r105_B01复核_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['年级','学科','在池','判定','IMG数','缺图数','题干长','题目id','资源id','seq','题型','题干摘要'])
        for r in sorted(res,key=lambda z:(z['inpool']==False,z['verdict'],z['gbl'] or '',z['rid'])):
            w.writerow([r['gbl'],r['sub'],'是' if r['inpool'] else '否',r['verdict'],r['nimg'],r['nmiss'],
                r['stem_len'],r['qid'],r['rid'],r['seq'],r['qt'],r['stem']])
    print('->',fp)
    by=collections.Counter((r['gbl'],r['sub'],r['verdict']) for r in b01 if r['inpool'])
    for k,n in sorted(by.items()): print(' ',k,n)

if __name__=='__main__': main()
