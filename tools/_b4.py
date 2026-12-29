import requests, re
r=requests.Session(); r.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
t=r.get('http://127.0.0.1:8000/paper/737987',timeout=120).text
txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t))
i=txt.find('______')
print('页:',txt[max(0,i-120):i+90])
