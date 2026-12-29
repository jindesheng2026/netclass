import requests
B='http://127.0.0.1:8000'
s=requests.Session()
s.post(B+'/login', data={'username':'teacher','password':'teacher123'})
r=s.get(B+'/teacher')
h=r.text
print('/teacher', r.status_code)
for k in ('试卷卡密（拼多多发货）','进入发码与检查页面','已发 0 个'):
    print('  含', k, k in h)
import re
m=re.findall(r'href="(/teacher/codes[^"]*)"', h)
print('  链接:', m)
