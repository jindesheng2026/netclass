import requests
B='http://127.0.0.1:8000'
s=requests.Session()
s.post(B+'/login', data={'username':'teacher','password':'teacher123'})
for p in ('/redeem','/home','/library','/teacher/codes'):
    r=s.get(B+p, allow_redirects=False); print('%-16s %s' % (p, r.status_code))
r=s.get(B+'/teacher/codes'); print('发码页空表', '验证码' in r.text, '| 已发 0' , '已发 0 个' in r.text)
