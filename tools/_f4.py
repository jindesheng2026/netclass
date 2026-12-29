# -*- coding: utf-8 -*-
import sqlite3, io, csv, os, re
DB=r'E:\jin\netclass\data\app.db'
c=sqlite3.connect(DB,timeout=180); c.text_factory=str; cur=c.cursor()
stem=("解方程：\n(1) x − 2 = x/3 + 4/3；\n(2) (x + 1)/2 − 1 = 2 + (2 − x)/4．")
ana=("（1）去分母，两边同乘 3：3x − 6 = x + 4，\n"
     "移项、合并：3x − x = 6 + 4，即 2x = 10，解得 x = 5；\n"
     "（2）去分母，两边同乘 4：2(x + 1) − 4 = 8 + (2 − x)，\n"
     "去括号、移项：2x + 2 − 4 = 10 − x，3x = 12，解得 x = 4．")
cur.execute("update questions set stem=?,analysis=?,cond_bad=0,cond_reason=NULL,pickable=1 where id=1840917",(stem,ana))
print('更新',cur.rowcount, cur.execute("select length(stem),pickable,cond_bad,answer from questions where id=1840917").fetchone())
c.commit()
p=r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
ex=os.path.exists(p)
with io.open(p,'a',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    if not ex: w.writerow(['题id','卷id','问题','处置','时间'])
    w.writerow([1840917,731120,'分式塌陷：x−2=x/3+4/3 被抽成 "x-2 = x+ ；" + 分母行 "3 3 2 4"','按原卷第19题重建（x−2=x/3+4/3；(x+1)/2−1=2+(2−x)/4），答案/解析本就正确','2026-12-05'])
print('留痕 ok')
# 全库同类扫描：题干里出现“只有数字和空格的一行”
bad=cur.execute("select id,resource_id,stem from questions where pickable=1 and coalesce(cond_bad,0)=0").fetchall()
pat=re.compile(r'(?:^|\n)\s*[\d][\d\s]{1,}\s*(?=\n|$)')
hit=[]
for qid,rid,s in bad:
    if not s: continue
    for m in pat.finditer(s):
        seg=m.group(0).strip()
        if len(seg)>=3 and seg.replace(' ','').isdigit():
            hit.append((qid,rid,seg,s[:70])); break
print('题干含孤立数字行的题：',len(hit))
import collections
print('涉及卷',len(set(x[1] for x in hit)))
p2=r'E:\jin\netclass\data\export\分式塌陷_孤立数字行_20261205.csv'
with io.open(p2,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','孤行','题干前70字'])
    w.writerows(hit)
print('清单',p2)
for x in hit[:6]: print('  ',x[0],'|',x[2],'|',x[3][:50])
