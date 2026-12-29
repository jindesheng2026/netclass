# -*- coding: utf-8 -*-
"""真实 HTTP 验收：老师发码 → 买家输码 → 生成 → 下载"""
import requests, re, sys

B = 'http://127.0.0.1:8000'
s = requests.Session()

# 1. 老师登录并发码
r = s.post(B + '/login', data={'username': 'teacher', 'password': 'teacher123'}, allow_redirects=True)
print('登录', r.status_code)
r = s.post(B + '/teacher/codes', data={'n': '2', 'grade': '', 'quota': '1'})
print('发码页 POST', r.status_code, len(r.text))
codes = re.findall(r'<code>([A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})</code>', r.text)
print('新码：', codes[:3])

# 2. 买家（新会话，未登录）
b = requests.Session()
r = b.get(B + '/redeem')
print('买家 GET /redeem', r.status_code)
r = b.post(B + '/redeem', data={'code': codes[0].replace('-', '').lower()}, allow_redirects=True)
print('输码', r.status_code, '进入组卷页' if '生成整套试卷' in r.text else '未进入')

r = b.get(B + '/make/plan?grade=八年级&term=上册')
print('单元接口', r.status_code, r.text[:90])

r = b.post(B + '/make/go', data={'grade': '八年级', 'term': '上册', 'subject': '数学',
                                 'edition': '北师大版（深圳）', 'unit': '1', 'mid': '1', 'final': '1'},
           allow_redirects=True, timeout=180)
print('生成', r.status_code, len(r.text), '含「已生成」' if '已生成' in r.text else r.text[:200])
m = re.search(r'已生成 (\d+) 份试卷', r.text)
print('份数:', m.group(1) if m else '?')

links = re.findall(r'href="(/make/paper/\d+)"', r.text)
print('预览链接数', len(links))
r = b.get(B + links[0] + '?ans=1')
print('预览页', r.status_code, len(r.text))

r = b.get(B + links[0] + '/docx')
print('docx', r.status_code, len(r.content), r.headers.get('Content-Type'))
open(r'E:\jin\netclass\data\export\_验收样卷.docx', 'wb').write(r.content)

zid = re.search(r'href="(/make/batch/\d+/zip)"', r.text)
r = b.get(B + zid.group(1), timeout=300)
print('zip', r.status_code, len(r.content))
open(r'E:\jin\netclass\data\export\_验收整包.zip', 'wb').write(r.content)

# 3. 越权：另一个买家访问别人的卷
c = requests.Session()
r = c.get(B + links[0], allow_redirects=False)
print('越权访问别人的卷 ->', r.status_code, '(应 403 或跳转)')
