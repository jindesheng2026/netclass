import requests,re
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
r=s.get('http://127.0.0.1:8000/paper/738486',timeout=30); t=r.text
print('len',len(t))
for m in re.finditer(r'21[．.]',t):
    print('...',re.sub(r'\s+',' ',t[max(0,m.start()-200):m.start()+400]));break
print('--- 分页线索')
for m in re.finditer(r'page=\d+',t): print(m.group(0))
