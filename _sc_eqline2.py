# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
ANS_LINE=re.compile(r'^=\s*[\d(（]')
SUB_LINE=re.compile(u'^[(（]\\s*\\d+\\s*[)）]')
CJK=re.compile(u'[\u4e00-\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%=%'"):
        if not st: continue
        ls=[x.rstrip() for x in st.split('\n')]
        for i,ln in enumerate(ls[:-1]):
            s=ln.strip()
            if not s or len(s)>40 or not ANS_LINE.match(s) or CJK.search(s): continue
            if SUB_LINE.match(ls[i+1].strip()):
                n+=1
                prev=(ls[i-1].strip()[:60] if i>0 else '')
                print('#%d'%n, qid, '行%d/%d'%(i,len(ls)))
                print('   上一行:',prev)
                print('   本  行:',s[:70])
                print('   下一行:',ls[i+1].strip()[:60])
                break
