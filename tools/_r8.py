import requests, sqlite3
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhyss59'},timeout=30) if False else s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=s.get('http://127.0.0.1:8000/paper/737944',timeout=120).text
for kw in ['95°','100°','105°','110°','95o']: print(kw, kw in t)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
print('残留 选项 数字o:', cur.execute("select count(*) from questions where pickable=1 and options like '%o\"%' and options like '%[0-9]o%'").fetchone())
print('1953553:', cur.execute('select options,answer from questions where id=1953553').fetchone())
