import requests,re,sqlite3
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
t=s.get('http://127.0.0.1:8000/q/1965441',timeout=30).text
i=t.find('q-stem')
print(re.sub(r'\s+',' ',t[i:i+900]))
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
print('---DB---')
print(c.execute("select repr from (select stem as repr from questions where id=1965441)").fetchone()[0])
print('---points/score---',c.execute("select points,score,difficulty,images from questions where id=1965441").fetchone())
