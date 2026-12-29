# -*- coding: utf-8 -*-
"""全库 B06 乱码题分级（dry-run 不改库）。
口径：
  真缺字 �(U+FFFD)；括号拼件 ìíîï（题干出现即公式残缺，降 B）；符号错位 £ç...（歧义，回源）；
  Ä/Å 为新运算合法符号，不计乱码。
分级：A 可留池 / B 回源 / B引流转B04b / C 出池候选。16 进程。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections, json
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); MEDIA=os.path.join(ROOT,'data','media')
TODAY=datetime.date.today().strftime('%Y%m%d')
IMG_TAG=re.compile(r'【IMG:([^】]*)】')
FFFD=re.compile(r'�')
BRACKET=re.compile(r'[ìíîï]')
GREEK=re.compile(r'[£çæöèøéùëûêúýþ]')
ARITH=re.compile(r'[ÄÅ]')  # 新运算中缀坏码（原卷多为 ⊗/★/*），待回源辨真符号，不可自动替换
WATER=re.compile(r'加微|微信|QQ[:：]?\s*\d|www\.|\.com|\.cn|同步资料|升学资讯|政策、资讯')

def media_exists(rid, imgs):
    d=os.path.join(MEDIA,str(rid))
    if not os.path.isdir(d): return False,0
    names=set(os.listdir(d)); hit=0
    for im in imgs:
        if im in names: hit+=1
    return hit>0, hit

def grade(x):
    qid,rid,seq,qt,stem,opts,ans,ana,images,ha,pick,fin,opts_bad,gbl,sub,dup= x
    stem=stem or ''; ans=(ans or '').strip(); ana=ana or ''
    imgs=IMG_TAG.findall(stem+ana)
    img_ok,nhit=media_exists(rid,imgs)
    stem_clean=re.sub(r'\s|【IMG:[^】]*】','',stem)
    fffd=len(FFFD.findall(stem+ana+ans))
    greek=len(GREEK.findall(stem+ana))
    bracket=len(BRACKET.findall(stem))
    arith=len(ARITH.findall(stem+ana+ans+opts))
    hit = fffd>0 or bracket>0 or greek>0 or arith>0
    try: arr=json.loads(opts) if opts and opts.strip().startswith('[') else []
    except Exception: arr=[]
    opt_ok = (qt!='choice') or len(arr)>=2
    inpool = (ha==1 and pick==1 and fin==1 and opts_bad==0 and dup is None)
    if not hit: return None
    if ha==0 or len(stem_clean)<6 or fffd>=5:
        g='C出池候选'
    elif WATER.search(stem):
        g='B引流转B04b'
    elif arith>0:
        g='B符号待辨'
    elif bracket==0 and len(stem_clean)>=15 and fffd==0 and opt_ok and (img_ok or greek<=2) and greek<=10:
        g='A可留池'
    else:
        g='B回源'
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,gbl=gbl,sub=sub,grade=g,ha=ha,
        inpool=inpool,stem_len=len(stem_clean),ana_len=len(re.sub(r'\s','',ana)),
        img=nhit,fffd=fffd,bracket=bracket,greek=greek,arith=arith,ans=ans[:14],
        stem=re.sub(r'\s+',' ',stem)[:70])

def _w(ch): return [r for r in (grade(x) for x in ch) if r]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    rows=con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
        q.has_answer,q.pickable,q.is_final,COALESCE(q.opts_bad,0) opts_bad,
        r.grade gbl,r.subject sub,r.dup_of dup
        FROM questions q JOIN resources r ON q.resource_id=r.id""").fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['options'],r['answer'],
           r['analysis'],r['images'],r['has_answer'],r['pickable'],r['is_final'],r['opts_bad'],
           r['gbl'],r['sub'],r['dup']) for r in rows]
    con.close()
    print('全库题量',len(data))
    nproc=min(16,mp.cpu_count())
    chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    print('B06 命中',len(res))
    fp=os.path.join(EXP,f'_r105_B06全库分级_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['年级','学科','分级','在池','题目id','资源id','seq','题型','有答案','题干长','解析长','图数','FFFD数','括号拼件','符号待辨','乱码数','答案','题干摘要'])
        order={'A可留池':0,'B回源':1,'B符号待辨':2,'B引流转B04b':3,'C出池候选':4}
        res.sort(key=lambda z:(z['gbl'] or '',z['sub'] or '',order[z['grade']],z['rid'],z['seq'] or 0))
        for r in res:
            w.writerow([r['gbl'],r['sub'],r['grade'],'是' if r['inpool'] else '否',r['qid'],r['rid'],r['seq'],r['qt'],
                        r['ha'],r['stem_len'],r['ana_len'],r['img'],r['fffd'],r['bracket'],r['arith'],r['greek'],r['ans'],r['stem']])
    print('->',fp)
    # 分布：年级×学科×分级（在池）
    by=collections.Counter((r['gbl'],r['sub'],r['grade']) for r in res if r['inpool'])
    print('\n在池 B06 分布:')
    for (g,s,gr),n in sorted(by.items()):
        print(f'  {g or "?":6s}{s or "?":6s}{gr:10s}{n:6d}')

if __name__=='__main__': main()
