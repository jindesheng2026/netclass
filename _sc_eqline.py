# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
# 判据：题干里某行以 "=" + 数字 开头（可带括号），该行不含中文，下一行是 (n) 或 （n） 子问
ANS_LINE=re.compile(r'^=\s*[\d(（]')
SUB_LINE=re.compile(u'^[(（]\\s*\\d+\\s*[)）]')
CJK=re.compile(u'[\u4e00-\u9fff]')
hits=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%=%'"):
        if not st: continue
        ls=[x.rstrip() for x in st.split('\n')]
        for i,ln in enumerate(ls[:-1]):
            s=ln.strip()
            if not s or len(s)>40: continue
            if not ANS_LINE.match(s): continue
            if CJK.search(s): continue
            if SUB_LINE.match(ls[i+1].strip()):
                hits.append((qid,i,s,ls[i+1].strip()[:40],len(ls)))
                break
print('命中',len(hits),'题')
for h in hits[:15]: print(h[0],'行%d'%h[1],'|',h[2],'→ 下一行:',h[3])
with open(r'E:\jin\netclass\data\export\答案式跑到子问前_候选_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
    wr=csv.writer(f); wr.writerow(['题号','行号','=?片段','下一行(子问)','题干行数']); wr.writerows(hits)
