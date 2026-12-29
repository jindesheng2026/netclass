# -*- coding: utf-8 -*-
import sqlite3, io, csv, os
DB=r'E:\jin\netclass\data\app.db'
c=sqlite3.connect(DB,timeout=180); c.text_factory=str; cur=c.cursor()
stem=("若实数 x、y 满足 |x − 8| + √(y − 4) = 0，则以 x、y 的值为边长的等腰三角形的周长为（　）")
opts='["20", "16", "20 或 16", "12"]'
ans='A'
ana=("本题考查非负数的性质与等腰三角形三边关系．\n"
     "∵ |x − 8| ≥ 0，√(y − 4) ≥ 0，且 |x − 8| + √(y − 4) = 0，\n"
     "∴ x − 8 = 0，y − 4 = 0，即 x = 8，y = 4．\n"
     "以 8、4 为边长的等腰三角形有两种情形：\n"
     "①腰长为 8、底边为 4：三边 8、8、4，满足两边之和大于第三边，周长 = 8 + 8 + 4 = 20；\n"
     "②腰长为 4、底边为 8：三边 4、4、8，因 4 + 4 = 8，不能构成三角形，舍去．\n"
     "∴ 周长为 20，故选 A．")
cur.execute("update questions set stem=?,options=?,answer=?,analysis=?,cond_bad=0,cond_reason=NULL,pickable=1,qtype='choice' where id=1948366",
            (stem,opts,ans,ana))
print('更新',cur.rowcount)
c.commit()
print(cur.execute("select id,length(stem),pickable,cond_bad,answer,qtype from questions where id=1948366").fetchone())
p=r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
ex=os.path.exists(p)
with io.open(p,'a',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    if not ex: w.writerow(['题id','卷id','问题','处置','时间'])
    w.writerow([1948366,737721,'题干乱插°、根号丢失、选项残损、答案错挂 B（应为 A=20）','按 PDF 文本重建题干/选项/解析，答案改 A，单题放回池','2026-12-05'])
print('留痕 ok')
# 同类量
for pat in ['%公式层失效(题级)%','%公式层失效%','%字母层丢失%']:
    r=cur.execute("select count(*),count(distinct resource_id) from questions where coalesce(cond_reason,'') like ?",(pat,)).fetchone()
    print(pat,'题',r[0],'卷',r[1])
print('该卷状态',cur.execute("select pickable,cond_bad,count(*) from questions where resource_id=737721 group by 1,2").fetchall())
