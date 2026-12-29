# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
pat=re.compile(r'＝\s*\(\s*([xymnab])([^\)]*)')
rows=[]; n=0
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,has_answer,pickable,is_final FROM questions"):
    n+=1; s=r['stem'] or ''
    m=pat.search(s)
    if not m: continue
    # 括号前紧邻等号，前3字符内不得有数字/斜杠/字母系数/分数分母 )
    i=m.start(); pre=s[max(0,i-4):i].replace(' ','')
    if pre and pre[-1] in '0123456789/)(abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
        continue
    # 排除单位换算/纯填空：题干无“方程/解方程/解是”等等式语境仍记，但标注
    ctx='方程' in s or '解是' in s or '解方程' in s or '求解' in s
    rows.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],int(ctx),pre,s[:80].replace("\n"," ")))
print("total",n,"tight",len(rows),"方程语境",sum(x[7] for x in rows),"pk1",sum(x[5]=='1' for x in rows))
with open(r"data\export\_r87_scan_B_tight.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","ctx","pre","stem"]); w.writerows(rows)
c.close()
