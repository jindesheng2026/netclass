import requests
B='http://127.0.0.1:8000'
s=requests.Session()
r=s.get(B+'/teacher/codes', allow_redirects=False)
print('未登录 /teacher/codes ->', r.status_code, r.headers.get('Location'))
r=s.get(B+'/teacher/codes', allow_redirects=True)
print('跟随跳转后:', r.status_code, '登录页' if '登录' in r.text else r.text[:80])
r=s.post(B+'/login?next=/teacher/codes', data={'username':'teacher','password':'teacher123'}, allow_redirects=True)
print('登录并回来:', r.status_code, '发码页' if '试卷验证码' in r.text else r.text[:80])
