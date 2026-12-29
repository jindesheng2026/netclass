# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
LINE=re.compile(r'\n[ \t　]*页[ \t　]*(?=\n)')
LINESTART=re.compile(r'\A[ \t　]*页[ \t　]*\n')
P2=re.compile(r'(?<=[。；，、）】])\s*页(?=\s|[【?.])|\s页(?=【)')
SECT=re.compile(r'\s*【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*[^】]*】\s*$')
def fix(s,strip_sect=False):
    s=LINE.sub('\n',s); s=LINESTART.sub('',s)
    s=P2.sub(' ',s)
    if strip_sect: s=SECT.sub('',s)
    return re.sub(r'\n{3,}','\n\n',s).strip()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,analysis from questions where pickable=1 and (stem like '%页%' or analysis like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%' or stem like '%【例%')").fetchall()
    chg=[]
    for qid,st,an in rows:
        st=st or ''; an=an or ''
        n1=fix(st,True); n2=fix(an,False)
        if n1!=st or n2!=an: chg.append((qid,st,n1,an,n2))
    print('候选 %d 变更 %d'%(len(rows),len(chg)))
    for x in chg[:4]:
        if x[3] and x[3]!=x[4]:
            print('  qid=%s 解析前:%s'%(x[0],repr(x[3][-60:])))
            print('       解析后:%s'%repr(x[4][-60:]))
    c.execute("drop table if exists _page_bak3")
    c.execute("create table _page_bak3(id integer primary key, stem text, analysis text)")
    ids=[x[0] for x in chg]
    for i in range(0,len(ids),500):
        c.execute("insert or ignore into _page_bak3 select id,stem,analysis from questions where id in (%s)"%','.join(str(x) for x in ids[i:i+500]))
    c.executemany('update questions set stem=?,analysis=? where id=?',[(x[2],x[4],x[0]) for x in chg])
    c.commit()
    print('已更新 %d 备份 %d'%(len(chg),c.execute('select count(*) from _page_bak3').fetchone()[0]))
    print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
    print('池内仍含页/题型:',c.execute("select count(*) from questions where pickable=1 and (stem like '%页%' or analysis like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%')").fetchone()[0])
