import requests, re
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=s.get('http://127.0.0.1:8000/paper/27255',timeout=120).text
i=t.find('枇杷')
print(repr(t[max(0,i-300):i+700]))
