import sqlite3, requests
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
print('池内题/带答案', cur.execute("select count(*),sum(has_answer) from questions where pickable=1").fetchone())
print('计算训练可挑题/答案', cur.execute("select count(*),sum(has_answer) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and q.pickable=1").fetchone())
print('计算训练总题/答案', cur.execute("select count(*),sum(has_answer) from questions q join resources r on r.id=q.resource_id where r.is_calc=1").fetchone())
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=20)
x=s.get('http://127.0.0.1:8000/calc',timeout=40); print('/calc',x.status_code,len(x.text))
