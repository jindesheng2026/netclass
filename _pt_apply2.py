# -*- coding: utf-8 -*-
import sys, re, difflib
sys.path.insert(0,r'E:\jin\netclass')
import db
FOOT='学生版|解析版|分层练习|同步练习|综合测试|考点训练|难点0?8|资料库|第 ?[0-9一二三四五六七八九十]+ ?讲'
LINE=re.compile(r'\n[ \t　]*页[ \t　]*\n(?:[^\n]{0,60}(?:%s)[^\n]*\n)?'%FOOT)
P2=re.compile(r'(?<=[。；，、）】])\s*页\s+(?:【IMG[^】]*】|[^\n]{0,60}(?:%s)[^\n]*)'%FOOT)
SECT=re.compile(r'\s*【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*[^】]*】\s*$')
def fix_st(s):
    s=LINE.sub('\n',s); s=P2.sub('',s); s=SECT.sub('',s)
    return re.sub(r'\n{3,}','\n\n',s)
def fix_an(s):
    s=LINE.sub('\n',s); s=P2.sub('',s)
    return re.sub(r'\n{3,}','\n\n',s)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,stem,analysis from questions where pickable=1 and (stem like '%页%' or analysis like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%' or stem like '%【例%')").fetchall()
chg=[]
for qid,st,an in rows:
    st=st or ''; an=an or ''
    n1=fix_st(st); n2=fix_an(an)
    if n1!=st or n2!=an: chg.append((qid,st,n1,an,n2))
print('变更 %d'%len(chg))
shown=0
for qid,st,n1,an,n2 in chg:
    if an and an!=n2 and shown<3:
        d=[x[1:][:60] for x in difflib.unified_diff(an.split('\n'),n2.split('\n'),n=0,lineterm='') if x.startswith('-') and not x.startswith('---')]
        if d:
            print('qid=%s 解析删除:%s'%(qid,d)); shown+=1
# apply
if not c.execute("select count(*) from sqlite_master where name='_page_bak3'").fetchone()[0]:
    c.execute("create table _page_bak3(id integer primary key, stem text, analysis text)")
    c.commit()
ids=[x[0] for x in chg]
for i in range(0,len(ids),500):
    sub=ids[i:i+500]
    c.execute("insert into _page_bak3 select id,stem,analysis from questions where id in (%s)"%','.join(str(x) for x in sub))
c.commit()
n=0
for qid,st,n1,an,n2 in chg:
    c.execute('update questions set stem=?,analysis=? where id=?',[n1,n2,qid]); n+=1
c.commit()
print('已更新 %d，备份 %d 行'%(n,c.execute('select count(*) from _page_bak3').fetchone()[0]))
print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
left=c.execute("select count(*) from questions where pickable=1 and (stem like '%页%' or analysis like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%')").fetchone()[0]
print('复检残留(池内):',left)
