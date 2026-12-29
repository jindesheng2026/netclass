import requests, re
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/737987',timeout=120).text
i=t.find('1955335')
print(t[i-200:i+900])
