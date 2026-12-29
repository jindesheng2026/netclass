# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
R_GAP = re.compile(r'[\u4e00-\u9fa5]\s+[\u4e00-\u9fa5]')
R_OP  = re.compile(r'[0-9]\s*[−+\-+=×÷<>]\s*[0-9]')
R_CT  = re.compile(r'[\u4e00-\u9fa5]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    for rid in (741269,731670,739538,741489):
        qs=c.execute('select id,seq,stem,images from questions where resource_id=? order by seq',[rid]).fetchall()
        g=sum(1 for q in qs if R_GAP.search(q[2] or ''))
        o=sum(1 for q in qs if R_OP.search(q[2] or '') and len(R_CT.findall(q[2] or ''))<15)
        im=sum(1 for q in qs if (q[3] or '') not in ('[]',''))
        print('rid=%s 题%d gap题%d 碎片题%d 有图%d gap比%.2f'%(rid,len(qs),g,o,im,g/len(qs)))
        print('   样例:',[ (q[2] or '').replace('\n',' ')[:46] for q in qs[:3]])
