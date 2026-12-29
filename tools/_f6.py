import requests
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
r=s.get('http://127.0.0.1:8000/q/1840917',timeout=30)
print('/q/1840917',r.status_code)
for kw in ['x − 2 = x/3 + 4/3','(x + 1)/2 − 1','x = 5','x = 4']:
    print(' 含',kw,':',kw in r.text)
