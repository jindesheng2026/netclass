import requests,re,sqlite3
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
r=s.get('http://127.0.0.1:8000/q/1948366',timeout=30)
print('/q/1948366',r.status_code)
for kw in ['√(y − 4)','周长为','20 或 16','故选 A']:
    print(' 含',kw,':',kw in r.text)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db');c.text_factory=str
print('池',c.execute('select count(*) from questions where pickable=1').fetchone()[0],'带答案',c.execute('select count(*) from questions where pickable=1 and has_answer=1').fetchone()[0])
