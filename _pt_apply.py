# -*- coding: utf-8 -*-
import sys, re, time
sys.path.insert(0,r'E:\jin\netclass')
import db
R_PAGE2=re.compile(r'\n[ \t　]*页[ \t　]*(?=\n)')
R_PAGE2B=re.compile(r'^[ \t　]*页[ \t　]*\n',re.M)
RI=re.compile(r'(?<!第)(?<!本)(?<!下)(?<!上)(?<!每)\s*页\s*')
R_SECTT=re.compile(r'\s*【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*[^】]*】\s*$')
def fix_stem(s):
    o=s
    s=R_PAGE2.sub('\n',s); s=R_PAGE2B.sub('',s); s=RI.sub(' ',s)
    s=R_SECTT.sub('',s)
    s=re.sub(r'\n{3,}','\n\n',s)
    return s
def fix_an(s):
    o=s
    s=R_PAGE2.sub('\n',s); s=R_PAGE2B.sub('',s); s=RI.sub(' ',s)
    return re.sub(r'\n{3,}','\n\n',s)
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,stem,analysis from questions where pickable=1 and (stem like '%页%' or analysis like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%')").fetchall()
print('候选 %d 条，扫描 %.1fs'%(len(rows),time.time()-t0))
chg=[]
for qid,st,an in rows:
    st=st or ''; an=an or ''
    n1=fix_stem(st); n2=fix_an(an)
    if n1!=st or n2!=an: chg.append((qid,st,an,n1,n2))
print('实际变更 %d 条'%len(chg))
for qid,st,an,n1,n2 in chg[:5]:
    print('--- qid',qid)
    print('  前:',repr(st[-70:]))
    print('  后:',repr(n1[-70:]))
if not c.execute("select count(*) from sqlite_master where name='_page_bak2'").fetchone()[0]:
    c.execute("create table _page_bak2(id integer primary key, stem text, analysis text)")
    c.execute("insert into _page_bak2 select id,stem,analysis from questions where id in (%s)"%','.join(str(x[0]) for x in chg) if chg else "select 1 where 0")
    c.commit()
n_upd=0
for qid,st,an,n1,n2 in chg:
    c.execute('update questions set stem=?,analysis=? where id=?',[n1,n2,qid]); n_upd+=1
c.commit()
print('已更新 %d 条，备份 _page_bak2 %d 行'%(n_upd,c.execute('select count(*) from _page_bak2').fetchone()[0]))
print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
left=c.execute("select count(*) from questions where pickable=1 and (stem like '%页%' or stem like '%【题型%')").fetchone()[0]
print('复检仍含页/题型(池内):',left)
