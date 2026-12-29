import requests, re, sqlite3
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/737987',timeout=120).text
print('len',len(t),'含1955335?','1955335' in t,'含再添加?','再添加' in t,'含等边三角形是轴?','等边三角形是轴对称' in t)
txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t))
for kw in ('再添加','添加一个条件','______'):
    i=txt.find(kw); print(kw,i, txt[max(0,i-70):i+110] if i>=0 else '')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
print('DB:', c.execute('select stem from questions where id=1955335').fetchone()[0][:90])
