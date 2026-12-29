import requests, re
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/737987',timeout=120).text
print('展开解析次数', t.count('展开答案与解析'))
q=r.get('http://127.0.0.1:8000/q/1955335',timeout=120).text
txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',q))
i=txt.find('再添加')
print('单题页:',txt[max(0,i-60):i+150] if i>=0 else txt[:300])
