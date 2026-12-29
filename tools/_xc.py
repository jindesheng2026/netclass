import requests, re
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/737520',timeout=120).text
txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t))
for kw in ['方程','分式','4x+y']:
    i=txt.find(kw)
    if i>0: print(kw,'>>',txt[max(0,i-90):i+230]); print()
