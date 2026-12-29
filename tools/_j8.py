import sqlite3,requests,re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print(cur.execute("select pickable,cond_bad,has_answer,qtype from questions where id=1961555").fetchone())
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
t=s.get('http://127.0.0.1:8000/q/1961555',timeout=30).text
i=t.find('已知')
print(re.sub(r'\s+',' ',t[max(0,i-120):i+520]))
