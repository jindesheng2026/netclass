import requests,re
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
t=s.get('http://127.0.0.1:8000/q/1965441',timeout=30).text
i=t.find('q-stem')
print(re.sub(r'\s+',' ',t[i:i+700]))
