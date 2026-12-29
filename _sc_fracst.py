# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
CJK=re.compile(u'[\u4e00-\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hits=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%分式%'").fetchall():
        if not st: continue
        s=st.replace('\n',' ').strip()
        if u'分式' in s:
            # 形态：'分式' 紧跟空格或 '的'，中间没有式子；或末尾 12 字符无中文
            if re.search(u'分式\\s+的?值', s) or not CJK.search(s[-12:]):
                hits.append((qid,s))
    print('候选',len(hits))
    for qid,s in hits[:10]: print(qid,'|',s[:130])
