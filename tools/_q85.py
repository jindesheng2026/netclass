import requests, re
for u,p in [('web_t','zhycsz59'),('teacher','teacher123')]:
    s=requests.Session()
    r=s.post('http://127.0.0.1:8000/login', data={'username':u,'password':p}, timeout=15, allow_redirects=True)
    ok = '/login' not in r.url
    print(u,'login ok?',ok,r.url)
    if ok:
        r2=s.get('http://127.0.0.1:8000/calc', timeout=30)
        h=r2.text
        print(' calc', r2.status_code, len(h), '计算训练:',h.count('计算训练'),'有理数:',h.count('有理数'),'份:',re.findall(r'(\d+)\s*份',h)[:5],'暂无:',h.count('暂无'))
        open(r'E:\jin\netclass\data\export\_calc_page.html','w',encoding='utf-8').write(h)
        break
