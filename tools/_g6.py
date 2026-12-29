import requests
s=requests.Session(); s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},timeout=30)
# 1) 首页池计数
r=s.get('http://127.0.0.1:8000/',timeout=30)
import re
for m in re.finditer(r'([\d,]{4,})\s*道?题', r.text):
    pass
print('首页状态',r.status_code)
# 2) 组卷：八年级数学 20 题
r2=s.post('http://127.0.0.1:8000/exam/new',data={'grade':'八年级','subject':'数学','n':'20','difficulty':''},timeout=60,allow_redirects=False)
print('组卷',r2.status_code,r2.headers.get('Location'))
