import requests,re
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
r=s.get('http://127.0.0.1:8000/q/1958379',timeout=30)
t=r.text
i=t.find('不等式组')
print(re.sub(r'\s+',' ',t[max(0,i-400):i+900]))
