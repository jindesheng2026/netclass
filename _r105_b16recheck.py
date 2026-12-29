# -*- coding: utf-8 -*-
"""B16 答案整图复核（全库 16 进程 dry-run）：answer 纯 IMG 时核查媒体图存在性。
图存在 -> 答案图承载可留；图缺失 -> 回源；answer 无图无文字 -> 真残缺。不改库。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); MEDIA=os.path.join(ROOT,'data','media')
TODAY=datetime.date.today().strftime('%Y%m%d')
IMG_TAG=re.compile(r'【IMG:([^】]*)】')

def check(x):
    qid,rid,seq,qt,ans,stem,ha,pick,fin,ob,dup,gbl,sub=x
    am=IMG_TAG.fullmatch((ans or '').strip())
    img=am.group(1).strip() if am else ''
    d=os.path.join(MEDIA,str(rid)); names=set(os.listdir(d)) if os.path.isdir(d) else set()
    ex=img in names if img else False
    inpool=(ha==1 and pick==1 and fin==1 and ob==0 and dup is None)
    if not img:
        v='非整图(误报)'
    elif ex:
        v='图承载可留'
    else:
        v='图缺失回源'
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,gbl=gbl,sub=sub,inpool=inpool,verdict=v,
        img=img,stem=re.sub(r'\s+',' ',stem or '')[:50])

def _w(ch): return [check(x) for x in ch]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    rows=con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.answer,q.stem,q.has_answer,q.pickable,q.is_final,
        COALESCE(q.opts_bad,0) ob,r.dup_of,r.grade gbl,r.subject sub
        FROM questions q JOIN resources r ON q.resource_id=r.id
        WHERE q.answer LIKE '%【IMG:%】%'""").fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['answer'],r['stem'],r['has_answer'],r['pickable'],
        r['is_final'],r['ob'],r['dup_of'],r['gbl'],r['sub']) for r in rows]
    con.close()
    print('answer 含 IMG 题量',len(data))
    nproc=min(16,mp.cpu_count()); chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    b16=[r for r in res if r['verdict']!='非整图(误报)']
    print('整图(全库)',len(b16),' 在池',sum(1 for r in b16 if r['inpool']))
    fp=os.path.join(EXP,f'_r105_B16复核_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['年级','学科','在池','判定','题型','图片文件','题目id','资源id','seq','题干摘要'])
        for r in sorted(res,key=lambda z:(z['inpool']==False,z['verdict'],z['gbl'] or '',z['rid'])):
            w.writerow([r['gbl'],r['sub'],'是' if r['inpool'] else '否',r['verdict'],r['qt'],r['img'],
                r['qid'],r['rid'],r['seq'],r['stem']])
    print('->',fp)
    by=collections.Counter((r['gbl'],r['verdict']) for r in b16 if r['inpool'])
    for k,n in sorted(by.items()): print(' ',k,n)

if __name__=='__main__': main()
