import requests, re
s=requests.Session()
r=s.post('http://127.0.0.1:8000/login', data={'username':'teacher','password':'teacher123'}, timeout=15, allow_redirects=True)
print('login', r.status_code, r.url)
r=s.get('http://127.0.0.1:8000/calc', timeout=20)
html=r.text
print('calc', r.status_code, len(html))
for kw in ['计算训练','有理数','整式化简求值','一元一次方程','综合提升','没有','暂无','还没有']:
    print(kw, html.count(kw))
m=re.search(r'(\d+)\s*份', html)
print('first份', m.group(0) if m else None)
print('title', re.search(r'<title>(.*?)</title>', html).group(1) if '<title>' in html else '')
