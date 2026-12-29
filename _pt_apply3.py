# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
FOOT='学生版|解析版|分层练习|同步练习|综合测试|考点训练|难点0?8|资料库|第 ?[0-9一二三四五六七八九十]+ ?讲'
LINE=re.compile(r'\n[ \t　]*页[ \t　]*\n(?:[^\n]{0,60}(?:%s)[^\n]*\n)?'%FOOT)
LINENOIMG=re.compile(r'\n[ \t　]*页[ \t　]*\n(?:([^\n]{0,60}(?:%s)[^\n]*)\n)?'%FOOT)
P2=re.compile(r'(?<=[。；，、）】])\s*页\s+(?:【IMG[^】]*】|[^\n]{0,60}(?:%s)[^\n]*)'%FOOT)
P2_NOIMG=re.compile(r'(?<=[。；，、）】])\s*页\s+(?:([^\n]{0,60}(?:%s)[^\n]*))?(?(1)(?<!【IMG))'%FOOT)
SECT=re.compile(r'\s*【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*[^】]*】\s*$')
def del_line(m):
    nxt=m.group(1) or ''
    if '【IMG' in nxt: return '\n页\n'   # 保留页行不动，避免丢图
    return '\n' if not nxt else '\n'
def del_p2(m):
    rest=m.group(0)
    if '【IMG' in rest: return rest    # 含图不动
    return ''
def fix_st(s):
    s=LINE.sub(del_line,s)
    for _ in range(2): s=P2.sub(del_p2,s)
    s=SECT.sub('',s)
    s=re.sub(r'\n{3,}','\n\n',s).strip()
    return s
def fix_an(s):
    s=LINE.sub(del_line,s)
    for _ in range(2): s=P2.sub(del_p2,s)
    s=re.sub(r'\n{3,}','\n\n',s).strip()
    return s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,analysis from questions where pickable=1 and (stem like '%页%' or analysis like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%' or stem like '%【例%')").fetchall()
    chg=[]
    for qid,st,an in rows:
        st=st or ''; an=an or ''
        n1=fix_st(st); n2=fix_an(an)
        if n1!=st or n2!=an: chg.append((qid,st,n1,an,n2))
    print('候选 %d 变更 %d'%(len(rows),len(chg)))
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
