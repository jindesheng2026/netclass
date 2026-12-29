# -*- coding: utf-8 -*-
import sys, re, os, csv, datetime
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
MED=r'E:\jin\netclass\data\media'
EXTS=['png','wmf','jpg','jpeg','gif','emf']
MAIN=re.compile(r'^(p\d+_\d+)')
OKTAIL={'','png','wmf','jpg','jpeg','gif','emf'}
def clean(s): return re.sub(u'[\ud800-\udfff]','',s or '')
def segs(t):
    out=[]
    for m in re.finditer(r'【IMG:', t):
        j=t.find('】', m.end()); k=t.find('【IMG:', m.end())
        if j<0 and k<0:
            out.append((m.start(), m.end(), t[m.end():], len(t))); break
        e=min([x for x in (j,k) if x>=0])
        if k>=0 and k==e: out.append((m.start(), m.end(), t[m.end():e], e))
    return out
def fix_one(rid,t):
    ch=0; bad=0; edits=[]
    for st0,en0,name,endpos in segs(t):
        nm=name.strip(); mb=MAIN.match(nm)
        if not mb: bad+=1; continue
        base=mb.group(1); rest=nm[len(base):].strip().lstrip('.')
        if rest.lower() not in OKTAIL: bad+=1; continue
        hit=None
        for e in EXTS:
            f=base+'.'+e
            if os.path.exists(os.path.join(MED,str(rid),f)): hit=f; break
        if not hit: bad+=1; continue
        m2=re.match(r'【IMG:([^】]*)】', t[endpos:])
        rep='' if (m2 and m2.group(1).strip()==hit) else ('【IMG:'+hit+'】')
        edits.append((st0,endpos,rep)); ch+=1
    for a,b,rep in sorted(edits, reverse=True): t=t[:a]+rep+t[b:]
    return t,ch,bad
rows_out=[]; mark=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _imghead_bak as select * from questions where 0")
    rows=c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1").fetchall()
    segs_before=sum(len(segs(st or ''))+len(segs(al or '')) for _,_,_,st,al in rows)
    print('改前池内断头段',segs_before)
    names={}
    for qid,rid,seq,st,al in rows:
        n1,c1,b1=fix_one(rid,st or ''); n2,c2,b2=fix_one(rid,al or '')
        if c1+c2==0:
            if b1+b2>0: mark.append((qid,rid,seq,b1+b2))
            continue
        if rid not in names:
            nm=c.execute("select name from resources where id=?",[rid]).fetchone()
            names[rid]=nm[0] if nm else ''
        c.execute("insert into _imghead_bak select * from questions where id=?",[qid])
        sets=[]; args=[]
        if c1: sets.append('stem=?'); args.append(n1)
        if c2: sets.append('analysis=?'); args.append(n2)
        c.execute("update questions set "+", ".join(sets)+" where id=?", args+[qid])
        rows_out.append([qid,rid,seq,clean(names[rid]),c1,c2,b1+b2])
        if b1+b2>0: mark.append((qid,rid,seq,b1+b2))
    now=c.execute("select id,stem,analysis from questions where pickable=1").fetchall()
    segs_after=sum(len(segs(st or ''))+len(segs(al or '')) for _,st,al in now)
    print('改后池内断头段',segs_after,'（-%d）'%(segs_before-segs_after))
    print('修好题',len(rows_out),'| 待打标题',len(mark))
    ts=datetime.datetime.now().isoformat(' ')
    for qid,rid,seq,n in mark:
        c.execute("insert into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) values(?,?,?,?,?,?,?,1)",
                  [qid,rid,'img_head_unfixed',2,'IMG 标记未闭合（断头名含正文/无对应文件），未自动修',ts,'gate_imghead'])
    pool=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('池量',pool)
p1=r'E:\jin\netclass\data\export\IMG标记补括号_修复_20261214.csv'
with open(p1,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','卷名','改stem段','改analysis段','未修段'])
    w.writerows(rows_out)
print('台账',p1,len(rows_out))
