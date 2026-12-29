import requests, re, zipfile, io
B='http://127.0.0.1:8000'
s=requests.Session()
s.post(B+'/login', data={'username':'teacher','password':'teacher123'})
b=requests.Session()
# 用一个新码
import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
code=c.execute("select code from redeem_codes where status='unused' order by id desc limit 1").fetchone()[0]
b.post(B+'/redeem', data={'code':code})
r=b.post(B+'/make/go', data={'grade':'七年级','term':'上册','subject':'数学','edition':'北师大版（深圳）','unit':'1','mid':'1','final':'1'}, allow_redirects=True, timeout=180)
m=re.search(r'已生成 (\d+) 份', r.text); print('份数', m.group(1))
bid=re.search(r'/make/batch/(\d+)', r.text).group(1)
r=b.get(B+'/make/batch/%s/zip'%bid, timeout=300)
print('zip', r.status_code, len(r.content))
open(r'E:\jin\netclass\data\export\_验收整包.zip','wb').write(r.content)
z=zipfile.ZipFile(io.BytesIO(r.content)); print('包内', len(z.namelist()), '个 docx')
print(z.namelist()[:3])
