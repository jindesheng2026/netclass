import sqlite3, requests, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
print('池', cur.execute('select count(*),sum(has_answer) from questions where pickable=1').fetchone())
print('1785919', cur.execute('select qtype,options,answer,pickable from questions where id=1785919').fetchone())
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/738063',timeout=120).text
i=t.find('其中分式有')
seg=t[i-100:i+900]
print('单选控件数', seg.count('type="radio"'))
print('文本:',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',seg))[:340])
