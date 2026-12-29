import requests,re,io
s=requests.Session()
s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
r=s.get('http://127.0.0.1:8000/q/1950306',timeout=30)
t=r.text
print('/q/1950306',r.status_code,'长度',len(t))
for kw in ['AB = AC','DE ⊥ AB','平分','垂直平分线段 EF','已知']:
    print('  含',kw,':',kw in t)
m=re.search(r'<div class="q-stem".*?</div>',t,re.S)
print('题干片段',re.sub(r'<[^>]+>','',(m.group(0) if m else ''))[:200])
