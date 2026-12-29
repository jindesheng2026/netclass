# -*- coding: utf-8 -*-
"""全库 B15 解析句级重复扫描（dry-run）。16 进程。
子类：整段双遍(重复>=3句 或 连续段落复现) / 单句呼应(模板误伤) / 碎片乱码(含cmap) / 串题讲义。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections, json
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export')
TODAY=datetime.date.today().strftime('%Y%m%d')
TAG=re.compile(r'^【(点评|分析|详解|答案|点睛|考点|解答|知识点)】')
BRACKET=re.compile(r'[ìíîï]'); FFFD=re.compile(r'�')
def ana_dup_count(ana):
    t=ana or ''
    if len(t)<40: return 0,[]
    parts=re.split(r'([。；;！？!?\n．.])',t); seen=set(); dups=[]
    for k in range(0,len(parts)-1,2):
        s=parts[k].strip()
        if len(s)>=16 and not TAG.match(s):
            if s in seen: dups.append(s)
            else: seen.add(s)
    return len(dups),dups

def classify(x):
    qid,rid,seq,qt,stem,opts,ans,ana,gbl,sub,ha,pick,fin,opts_bad,dup=x
    ana=ana or ''
    n,dups=ana_dup_count(ana)
    if n==0: return None
    if FFFD.search(ana) or BRACKET.search(ana):
        sub3='碎片乱码(并入B06)'
    elif n>=3:
        sub3='整段双遍(人工去重)'
    elif n>=2:
        sub3='多句呼应(待复核)'
    else:
        sub3='单句呼应(模板误伤)'
    inpool=(ha==1 and pick==1 and fin==1 and opts_bad==0 and dup is None)
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,gbl=gbl,sub=sub,ha=ha,inpool=inpool,
        ndup=n,cls=sub3,ana_len=len(re.sub(r'\s','',ana)),
        dup=re.sub(r'\s+',' ',dups[0])[:50] if dups else '')

def _w(ch): return [r for r in (classify(x) for x in ch) if r]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    rows=con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
        r.grade gbl,r.subject sub,q.has_answer,q.pickable,q.is_final,COALESCE(q.opts_bad,0) opts_bad,r.dup_of
        FROM questions q JOIN resources r ON q.resource_id=r.id""").fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['options'],r['answer'],r['analysis'],
           r['gbl'],r['sub'],r['has_answer'],r['pickable'],r['is_final'],r['opts_bad'],r['dup_of']) for r in rows]
    con.close()
    print('全库题量',len(data))
    nproc=min(16,mp.cpu_count())
    chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    print('B15 命中',len(res),' 在池',sum(1 for r in res if r['inpool']))
    fp=os.path.join(EXP,f'_r105_B15全库分级_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['年级','学科','子类','在池','题目id','资源id','seq','题型','重复句数','解析长','首重复句'])
        res.sort(key=lambda z:(z['gbl'] or '',z['sub'] or '',z['cls'],z['rid'],z['seq'] or 0))
        for r in res:
            w.writerow([r['gbl'],r['sub'],r['cls'],'是' if r['inpool'] else '否',r['qid'],r['rid'],r['seq'],
                        r['qt'],r['ndup'],r['ana_len'],r['dup']])
    print('->',fp)
    by=collections.Counter((r['gbl'],r['sub'],r['cls']) for r in res if r['inpool'])
    print('\n在池 B15 分布:')
    for k,n in sorted(by.items()): print(' ',k,n)

if __name__=='__main__': main()
