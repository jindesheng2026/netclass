# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
os.makedirs(os.path.join(ROOT,'scratch','D34'),exist_ok=True)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
frag=re.compile(r'[𝐴-𝑍𝑎-𝑧]\n\s*=')
rows=db.execute("SELECT id,resource_id,qtype,pickable,has_answer,answer,stem,analysis FROM questions WHERE pickable=1").fetchall()
out=[]
for r in rows:
    n=len(frag.findall(r['stem'] or ''))+len(frag.findall(r['analysis'] or ''))
    if n:
        ans_in=bool((r['answer'] or '').strip())
        out.append((r['id'],r['resource_id'],r['qtype'],r['has_answer'],ans_in,n,
                    (r['stem'] or '').replace('\n','¶')[:70]))
out.sort(key=lambda x:(not x[4],x[1]))
p=os.path.join(ROOT,'scratch','D34','公式跨行切段_候选.csv')
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qtype','has_answer','ans在位','碎片数','stem前70'])
    w.writerows(out)
ans_in=sum(1 for x in out if x[4]); ans_out=len(out)-ans_in
print('总',len(out),'答案在位',ans_in,'缺答案',ans_out,'卷',len(set(x[1] for x in out)))
print('清单',p)
db.close()
