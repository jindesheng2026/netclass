import sqlite3, re, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.name, r.path, r.grade, r.category, count(*), sum(q.has_answer)
 from questions q join resources r on r.id=q.resource_id
 where q.kp='勾股定理' and q.pickable=1 and coalesce(r.edition,'') in ('','未标注版本')
 group by r.id""").fetchall()
print('卷', len(rows))
pat=collections.Counter()
for i,(rid,name,path,grade,cat,n,ans) in enumerate(rows):
    t=(name or '')+' '+(path or '')
    for kw in ['中考','真题','模拟','期末','期中','月考','单元','专题','复习','汇编','同步','培优','竞赛','押题','预测']:
        if kw in t: pat[kw]+=1
print(pat.most_common())
print('--- 前30卷名 ---')
for r in rows[:30]: print(r[1],'|',r[3],'|',r[4])
