# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
qid=1763359
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    new=re.sub(u'则n为\\s+﹣2\\s*$', u'则n为 ______', st)
    assert new!=st, '未匹配'
    c.execute('create table if not exists _ansstem_bak as select * from questions where 0')
    c.execute('delete from _ansstem_bak')
    c.execute('insert into _ansstem_bak select * from questions where id=?',[qid])
    c.execute('update questions set stem=? where id=?',[new,qid])
    c.commit()
    print('修好:', repr(c.execute("select stem from questions where id=?",[qid]).fetchone()[0]))

    # 全库清单
    PUN=u' ．。，；：、,;:.'
    def norm(s): return re.sub(r'\s+','',s or '')
    rows=c.execute("""select id,resource_id,stem,answer from questions
                      where pickable=1 and has_answer=1 and stem is not null and answer is not null""").fetchall()
    hits=[]
    for q,rid,s,an in rows:
        a=(an or '').strip().strip(PUN)
        if not a or len(a)>10: continue
        if not re.search(u'[0-9A-Za-z\\u4e00-\\u9fa5]', a): continue
        if re.search(u'[、，,]', a): continue
        a2=norm(a); pos=None
        for mm in re.finditer(re.escape(a2), s):
            if re.sub(r'[\s。．.,，；;]','',s[mm.end():])=='': pos=mm.start(); break
        if pos is None or pos==0: continue
        prev=s[pos-1]; prev2=s[pos-2] if pos>1 else ''
        if (prev==u'_') or (prev.isspace() and prev2 in u'为是＝=：:得'):
            hits.append((q,rid,a2,s[max(0,pos-40):pos+len(a2)].replace('\n','⏎')))
out=r'E:\jin\netclass\data\export\题干黏答案_候选清单_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.field_size_limit(1<<30)
    w.writerow(['id','resource_id','答案值','题干尾部上下文'])
    for h in hits: w.writerow(h)
print('清单:',len(hits),out)
