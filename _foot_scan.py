# -*- coding: utf-8 -*-
import sys, re, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
FOOT=re.compile(r'(?:（学生版）|（解析版）|(?:学生版|解析版)$|分层练习|同步练习|综合测试|考点训练|资料库|第\s*[0-9一二三四五六七八九十]+\s*讲)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1").fetchall()
hit=[]
for qid,rid,seq,st,an in rows:
    st=st or ''
    for ln in st.split('\n'):
        if len(ln)<70 and FOOT.search(ln) and not re.match(r'^\s*(?:【IMG|[（(][0-9A-D一-四])',ln):
            hit.append((qid,rid,seq,st,ln)); break
print('池内题干含页脚卷名行:',len(hit))
import collections
for r in random.sample(hit,10) if len(hit)>=10 else hit:
    print('---- qid=%s rid=%s'%(r[0],r[1]))
    print('  残留行:',r[4][:60])
    print('  题干:',(r[3] or '').replace('\n','⏎')[:120])
