# -*- coding: utf-8 -*-
"""全库 B14 IMG 断头复核（dry-run）。
判真断头：① 题干/解析存在未闭合【IMG:（无】到结尾）；② 标记引用的媒体文件在 media/<rid>/ 缺失。
误报：所有 IMG 标记闭合且文件存在。16 进程。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections, json
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); MEDIA=os.path.join(ROOT,'data','media')
TODAY=datetime.date.today().strftime('%Y%m%d')
IMG_TAG=re.compile(r'【IMG:([^】]*)】')
OPEN=re.compile(r'【IMG:[^】]*$')

def check(x):
    qid,rid,seq,qt,stem,ana,ha,pick,fin,opts_bad,dup,gbl,sub=x
    stem=stem or ''; ana=ana or ''; text=stem+'\n'+ana
    imgs=IMG_TAG.findall(text)
    missing=[]
    d=os.path.join(MEDIA,str(rid))
    names=set(os.listdir(d)) if os.path.isdir(d) else set()
    for im in imgs:
        im=im.strip()
        if im and im not in names: missing.append(im)
    unclosed = bool(OPEN.search(stem.strip())) or bool(OPEN.search(ana.strip()))
    # 残留孤立左括号
    loose_open = text.count('【IMG:') - len(imgs)
    inpool=(ha==1 and pick==1 and fin==1 and opts_bad==0 and dup is None)
    if unclosed or missing or loose_open>0:
        verdict='真断头'
        why=[]
        if unclosed: why.append('未闭合')
        if missing: why.append(f'缺文件{len(missing)}')
        if loose_open>0: why.append(f'孤立标记{loose_open}')
    else:
        verdict='误报'
        why=[]
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,gbl=gbl,sub=sub,inpool=inpool,
        verdict=verdict,why=';'.join(why),nimg=len(imgs),
        stem=re.sub(r'\s+',' ',stem)[:60])

def _w(ch): return [check(x) for x in ch]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    rows=con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.analysis,
        q.has_answer,q.pickable,q.is_final,COALESCE(q.opts_bad,0) opts_bad,r.dup_of,
        r.grade gbl,r.subject sub
        FROM questions q JOIN resources r ON q.resource_id=r.id""").fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['analysis'],
        r['has_answer'],r['pickable'],r['is_final'],r['opts_bad'],r['dup_of'],r['gbl'],r['sub']) for r in rows]
    con.close()
    print('全库题量',len(data))
    nproc=min(16,mp.cpu_count())
    chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    b14=[r for r in res if r['verdict']=='真断头']
    print('真断头(全库)',len(b14),' 在池',sum(1 for r in b14 if r['inpool']))
    fp=os.path.join(EXP,f'_r105_B14复核_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['年级','学科','在池','判定','原因','题目id','资源id','seq','题型','IMG数','题干摘要'])
        order={'真断头':0,'误报':1}
        for r in sorted(res,key=lambda z:(z['inpool']==False,order[z['verdict']],z['gbl'] or '',z['rid'])):
            w.writerow([r['gbl'],r['sub'],'是' if r['inpool'] else '否',r['verdict'],r['why'],
                r['qid'],r['rid'],r['seq'],r['qt'],r['nimg'],r['stem']])
    print('->',fp)
    by=collections.Counter((r['gbl'],r['sub'],r['verdict']) for r in b14 if r['inpool'])
    print('在池真断头分布:')
    for k,n in sorted(by.items()): print(' ',k,n)

if __name__=='__main__': main()
