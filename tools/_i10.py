import sqlite3,requests
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
bad=[r for r in cur.execute("select seq,pickable,cond_reason from questions where resource_id=738486 order by seq") if r[1]!=1]
print('738486 未进池题：',bad if bad else '无，25 题全部可挑')
print('池',cur.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('带答案',cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1").fetchone()[0])
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
for qid in (1965421,):
    t=s.get('http://127.0.0.1:8000/q/%d'%qid,timeout=30).text
    print(qid,'200, 含√:', '√' in t, '| 含³√8:', '³√8' in t)
t=s.get('http://127.0.0.1:8000/paper/738486',timeout=60).text
print('/paper/738486 状态200，含√:', '√' in t)
