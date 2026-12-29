# -*- coding: utf-8 -*-
"""B21 答案标签无结论全库 dry-run 分级：解析抽最终结论，判干净度。
高置信可回填：结论去噪后为安全字符集(数字/字母/°/±/=/./,/−/变量/括号/角)、长度1-15、无中文乱码。
噪声/空/含IMG/乱码 -> 留回源。不改库。16 进程。
"""
import sqlite3, os, csv, re, datetime, multiprocessing as mp, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export')
TODAY=datetime.date.today().strftime('%Y%m%d')
ANS=re.compile(r'(?:故答案为|答案为)\s*[:：]?\s*([^\n。；;】]*)')
SAFE=re.compile(r'^[A-Da-d0-9°±=.,/\-()（）xy-zαβ∠∶ ]+$')
IMG=re.compile(r'【IMG:[^】]*】')
CJK=re.compile(r'[一-鿿]')
GARB=re.compile(r'[ìíîï£çæöèøéùëûêúÄÅ�]')
OPT_RE=re.compile(r'[A-Da-d]．\s*[A-Da-d]．')

def extract(ana):
    ana=ana or ''
    m=ANS.search(ana)
    if m:
        c=IMG.sub('',m.group(1)).strip(' ．.。,，:：')
        return c, True
    return '', False

def clean(c):
    c=c.strip()
    c=re.sub(r'^[（(]?[A-Da-d][）)]?\s*[．.、:：]?','',c)
    return c.strip(' ．.。,，:：')

def judge(x):
    qid,rid,seq,qt,ans,ana,stem,ha,pick,fin,opts_bad,dup,gbl,sub=x
    raw,hasmark=extract(ana)
    c=clean(raw)
    inpool=(ha==1 and pick==1 and fin==1 and opts_bad==0 and dup is None)
    qtl=(qt or '').lower()
    if not hasmark:
        v='回源·无答案标记'
    elif not c:
        v='回源·无结论'
    elif GARB.search(c):
        v='回源·乱码结论'
    elif CJK.search(c):
        v='回源·含中文'
    elif IMG.search(c) or len(c)>15:
        v='回源·过长/含图'
    elif 'fill' not in qtl:
        v='回源·非填空'
    elif OPT_RE.search(stem or ''):
        v='回源·题干含选项'
    elif SAFE.match(c) and re.search(r'[0-9A-Za-z°]',c):
        v='高置信可回填'
    else:
        v='回源·噪声结论'
    return dict(qid=qid,rid=rid,seq=seq,qt=qt,gbl=gbl,sub=sub,inpool=inpool,
        verdict=v,ans=(ans or '')[:20],concl=c[:30],stem=re.sub(r'\s+',' ',stem or '')[:40])

def _w(ch): return [judge(x) for x in ch]

def main():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    # 仅扫 answer 为【知识点】标签的题
    rows=con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.answer,q.analysis,q.stem,q.has_answer,q.pickable,q.is_final,
        COALESCE(q.opts_bad,0) opts_bad,r.dup_of,r.grade gbl,r.subject sub
        FROM questions q JOIN resources r ON q.resource_id=r.id
        WHERE q.answer LIKE '【知识点】%'""").fetchall()
    data=[(r['id'],r['resource_id'],r['seq'],r['qtype'],r['answer'],r['analysis'],r['stem'],r['has_answer'],r['pickable'],
        r['is_final'],r['opts_bad'],r['dup_of'],r['gbl'],r['sub']) for r in rows]
    con.close()
    print('B21 标签答案题量',len(data),' 在池',sum(1 for x in data if x[7]==1 and x[8]==1 and x[9]==1 and x[10]==0 and x[11] is None))
    nproc=min(16,mp.cpu_count()); chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    fp=os.path.join(EXP,f'_r105_B21复核_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['年级','学科','在池','判定','题目id','资源id','seq','题型','现答案','抽结论'])
        for r in sorted(res,key=lambda z:(z['inpool']==False,z['verdict'],z['gbl'] or '',z['rid'])):
            w.writerow([r['gbl'],r['sub'],'是' if r['inpool'] else '否',r['verdict'],r['qid'],r['rid'],r['seq'],r['qt'],r['ans'],r['concl']])
    print('->',fp)
    by=collections.Counter((r['gbl'],r['verdict']) for r in res if r['inpool'])
    for k,n in sorted(by.items()): print(' ',k,n)

if __name__=='__main__': main()
