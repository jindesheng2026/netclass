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
        if u'IMG' in s or u'FIG' in s: continue
        if re.search(u'分式[\\s\\u3000]*的', s):
            tail=re.sub(u'[\\s\\u3000]+',' ',s)
            # 末尾 14 字符内出现字母/数字运算符，且该题结尾不是中文问句
            if re.search(u'[A-Za-z0-9＋+\\-−×÷≠≤≥=]', tail[-16:]) and not re.search(u'[？?）)]$', tail[-4:]):
                hits.append((qid,tail))
    print('真同型候选',len(hits))
    for qid,s in hits[:12]: print(qid,'|',s[:120])
    print('...')
    for qid,s in hits[-4:]: print(qid,'|',s[:120])
