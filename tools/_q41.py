import sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import pick_rules
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('池内', cur.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('池内带答案', cur.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
print('池内未标科目', cur.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and coalesce(trim(r.subject),'')=''""").fetchone()[0])
# 直接验 cond 规则本身（不看 cond_bad 以外的兜底）：拿 3 个空科目题算唯一来源表达式
expr = pick_rules.cond('q','r.subject')
for r in cur.execute("""select q.id, substr(q.stem,1,20), (case when """+expr.replace('%','%%').replace("'","''")+""" then 1 else 0 end) as ok
 from questions q join resources r on r.id=q.resource_id
 where coalesce(trim(r.subject),'')='' limit 3"""):
    print('  规则判定', r)
for r in cur.execute("""select coalesce(nullif(r.subject,''),'未标'), count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 group by 1 order by 2 desc"""):
    print('  ', r)
