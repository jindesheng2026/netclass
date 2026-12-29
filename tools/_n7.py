import sqlite3,requests,re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
for i in (1959155,1959156,1959157,1959159):
    print(i,c.execute("select pickable,cond_bad,opts_bad,cond_reason,images from questions where id=?",(i,)).fetchone())
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
for i in (1959156,1959159,1959157):
    t=s.get('http://127.0.0.1:8000/q/%d'%i,timeout=30).text
    j=t.find('q-stem'); print('---',i,re.sub(r'\s+',' ',t[j:j+330]))
