import requests
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
r=s.get('http://127.0.0.1:8000/q/1958379',timeout=30)
print('status',r.status_code)
for kw in ['3x + 1 > 0','0.5x − 1 < 0','−1/3 < x < 2','x < −1/3']:
    print(' 含',kw,':',kw in r.text)
