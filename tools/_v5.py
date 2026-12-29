import sqlite3, requests
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
s=cur.execute('select stem from questions where id=1288627').fetchone()[0]
s=s.replace('如下：，他准备','如下：他准备').replace('如下：，','如下：')
cur.execute('update questions set stem=? where id=1288627',(s,)); c.commit()
print(cur.execute('select stem from questions where id=1288627').fetchone()[0])
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/27255',timeout=120).text
i=t.find('枇杷')
import re
print('页面:',re.sub(r'<[^>]+>','',t[i:i+520])[:400])
