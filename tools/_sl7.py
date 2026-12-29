import requests,re
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=60)
p=s.get('http://127.0.0.1:8000/paper/35005',timeout=180)
t=p.text
print(p.status_code, len(t))
print('计算：出现', t.count('计算：'))
print(re.findall(r'计算：[^<]{0,20}',t)[:5])
print('答案块', '答案' in t)
