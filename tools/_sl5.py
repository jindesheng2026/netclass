import requests, re
s=requests.Session()
r=s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
print('login',r.status_code)
for url in ['/calc','/calc?grade=七年级','/calc?grade=二年级']:
    p=s.get('http://127.0.0.1:8000'+url,timeout=120)
    t=p.text
    print(url,p.status_code,len(t))
    for m in re.findall(r'(\d+)\s*(?:道|题)',t)[:6]: pass
    m=re.search(r'共\s*(\d+)\s*题',t)
    print('  共X题',m.group(1) if m else None, '| 含计算：', '计算：' in t)
