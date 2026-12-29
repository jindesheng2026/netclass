# -*- coding: utf-8 -*-
"""B06 乱码题可救性分级（dry-run 不改库）。
A 可留池：有答案+题干够长+题干无括号拼件+(有在存媒体图 或 乱码<=2)+无FFFD
B 回源  ：有答案但残缺/乱码多/无图/题干括号拼件
C 出池候选：无答案 或 题干空 或 满屏FFFD
16 进程并行。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections, json
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); MEDIA=os.path.join(ROOT,'data','media')
TODAY=datetime.date.today().strftime('%Y%m%d')
IMG_TAG=re.compile(r'【IMG:([^】]*)】')
FFFD=re.compile(r'�')
BRACKET=re.compile(r'[ìíîï]')
GREEK=re.compile(r'[£çæöèøéùëûêú]')
WATER=re.compile(r'加微|微信|QQ[:：]?\s*\d|www\.|\.com|\.cn|同步资料|升学资讯|政策、资讯')

def media_exists(rid, imgs):
    d=os.path.join(MEDIA,str(rid))
    if not os.path.isdir(d): return False,0
    names=set(os.listdir(d)); hit=0
    for im in imgs:
        if im in names: hit+=1
    return hit>0, hit

def grade(x):
    qid,rid,seq,qt,stem,opts,ans,ana,images,ha,pick,fin,opts_bad= x
    stem=stem or ''; ans=(ans or '').strip(); ana=ana or ''
    imgs=IMG_TAG.findall(stem+ana)
    img_ok,nhit=media_exists(rid,imgs)
    stem_clean=re.sub(r'\s|【IMG:[^】]*】','',stem)
    fffd=len(FFFD.findall(stem+ana+ans))
    greek=len(GREEK.findall(stem+ana))
    bracket=len(BRACKET.findall(stem))
    try: arr=json.loads(opts) if opts and opts.strip().startswith('[') else []
    except Exception: arr=[]
    opt_ok = (qt!='choice') or len(arr)>=2
    if ha==0 or len(stem_clean)<6 or fffd>=5:
        g='C出池候选'
    elif WATER.search(stem):
        g='B引流转B04b'
    elif bracket==0 and len(stem_clean)>=15 and fffd==0 and opt_ok and (img_ok or greek<=2) and greek<=10:
        g='A可留池'
    else:
        g='B回源'
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,grade=g,ha=ha,
        stem_len=len(stem_clean),ana_len=len(re.sub(r'\s','',ana)),
        img=nhit,fffd=fffd,bracket=bracket,greek=greek,ans=ans[:14],
        stem=re.sub(r'\s+',' ',stem)[:70])

def _w(ch): return [grade(x) for x in ch]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    pool=list(csv.DictReader(open(os.path.join(EXP,f'_r105_B06分型_{TODAY}.csv'),encoding='utf-8-sig')))
    ids=[int(r['id']) for r in pool]
    ph=','.join('?'*len(ids))
    rows=con.execute(f"""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
        has_answer,pickable,is_final,COALESCE(opts_bad,0) opts_bad FROM questions WHERE id IN ({ph})""",ids).fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['options'],r['answer'],
           r['analysis'],r['images'],r['has_answer'],r['pickable'],r['is_final'],r['opts_bad']) for r in rows]
    con.close()
    nproc=min(16,mp.cpu_count())
    chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    c=collections.Counter(r['grade'] for r in res)
    print('B06 分级',dict(c))
    fp=os.path.join(EXP,f'_r105_B06分级_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['分级','题目id','资源id','seq','题型','有答案','题干长','解析长','图数','FFFD数','括号拼件','乱码数','答案','题干摘要'])
        order={'A可留池':0,'B回源':1,'B引流转B04b':2,'C出池候选':3}
        for r in sorted(res,key=lambda z:(order[z['grade']],z['rid'],z['seq'] or 0)):
            w.writerow([r['grade'],r['qid'],r['rid'],r['seq'],r['qt'],r['ha'],r['stem_len'],r['ana_len'],
                        r['img'],r['fffd'],r['bracket'],r['greek'],r['ans'],r['stem']])
    print('->',fp)
    for g in ['A可留池','B回源','B引流转B04b','C出池候选']:
        sub=[r for r in res if r['grade']==g]
        print(f'  {g}: {len(sub)} 题, {len({r["rid"] for r in sub})} 卷')

if __name__=='__main__': main()
