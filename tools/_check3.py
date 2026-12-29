import requests, re
B='http://127.0.0.1:8000'
s=requests.Session()
r=s.post(B+'/login', data={'username':'teacher','password':'teacher123'})
r=s.get(B+'/teacher/codes')
print('发码页', r.status_code, '含绑定表单' if '绑定拼多多订单条码' in r.text else '无表单')
codes=re.findall(r'<code>([A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})</code>', r.text)
print('已有码', len(codes), codes[:2])
# 绑定测试
if codes:
    r=s.post(B+'/teacher/codes/bind', data={'pairs':'2023120300001,%s' % codes[0]}, allow_redirects=True)
    print('绑定', r.status_code, '已绑定' if '已绑定' in r.text else r.text[:100])
print('全站巡检:')
for p in ('/redeem','/make','/home','/library'):
    r=s.get(B+p, allow_redirects=False)
    print('  %-10s %s' % (p, r.status_code))
