import requests
s=requests.Session()
r=s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},allow_redirects=True,timeout=20)
print('login',r.status_code)
for u in ['/','/calc','/paper','/practice']:
    try:
        x=s.get('http://127.0.0.1:8000'+u,timeout=30); print(u,x.status_code,len(x.text))
    except Exception as e: print(u,'ERR',e)
