import requests,re
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
for rid in (36930,37050,738343):
    p=s.post('http://127.0.0.1:8000/exam/start/paper/%d'%rid,data={'group':'1'},allow_redirects=True,timeout=120)
    print(rid,p.status_code,p.url, '组' if '组' in p.text else '')
    if 'eid=' not in p.url and '/exam/' not in p.url:
        m=re.search(r'alert|flash|提示',p.text); print('  未开考，检查提示')
