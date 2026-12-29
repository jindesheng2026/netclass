# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
UNIT=re.compile(u'(\\d+\\.?\\d*)\\s*×\\s*10\\s*([1-9])\\s*(kg/m3|kg/m³|m3|cm3|dm3|mm3|Pa|kPa|N|W|J/kg|J/\\(kg|J|L|g/cm3|g/m3|g/L)')
BAD=re.compile(u'×\\s*10\\s*[0-9]{1,2}\\s*(=|%|元|米|分钟|个|人|倍)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f: continue
            for m in UNIT.finditer(f):
                i=m.start()
                rows.append((qid,lab,m.group(0),m.group(2),m.group(3),f[max(0,i-25):i+len(m.group(0))+18].replace(chr(10),'~')))
    print('单位后缀判据',len(rows),'处',len(set(x[0] for x in rows)),'题')
    print('单位分布:',Counter(x[4] for x in rows).most_common(10))
    print('指数分布:',Counter(x[3] for x in rows).most_common())
    for r in rows[:8]: print('  #%d %s |'%(r[0],r[1]),r[5])
    print()
    n=0
    for qid,st in c.execute("select id,stem from questions where pickable=1"):
        if st and BAD.search(st):
            n+=1
            if n<=8: print('  反例:',st[max(0,BAD.search(st).start()-25):BAD.search(st).start()+20].replace(chr(10),'~'))
    print('反例（=/%/单位 后缀）',n,'题')
