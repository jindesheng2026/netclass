# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 733812 全卷 s1-8 ===')
    for r in c.execute("select seq,qtype,substr(stem,1,70),substr(answer,1,26),length(analysis),pickable from questions where resource_id=733812 order by seq limit 8").fetchall():
        print(' s%-2d %-6s len(anl)%-5d pk%d %-50s | %s'%(r[0],r[1],r[4],r[5],(r[2] or '').replace('\n','⏎')[:50],(r[3] or '').replace('\n','⏎')[:26]))
    print()
    vols=c.execute("select id,name,question_count from resources where name like '%第%讲%' order by id").fetchall()
    print('卷名含「第N讲」的卷',len(vols))
    KW=re.compile(r'^(设出|方程思想|难点是|注意|方法|思想|思路|技巧|小结|知识点|要点|总结|解法|步骤|分析)')
    tot=0; hit=[]
    for vid,nm,qc in vols:
        for r in c.execute("select seq,qtype,substr(stem,1,200),answer,pickable from questions where resource_id=? and pickable=1 order by seq",[vid]).fetchall():
            s=r[2] or ''
            if not s.strip() or len(s)>250: continue
            f=s.split('\n')[0].strip()
            if len(f)>16 or not KW.match(f): continue
            hit.append((r[0],vid,r[1],f,(nm or '')[:40])); tot+=1
    print('其中方法段 stem 候选',tot)
    for h in hit[:30]: print('  q',h[0],'rid',h[1],'s',h[2],'|',h[3],'|',h[4])
