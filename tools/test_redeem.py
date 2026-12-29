# -*- coding: utf-8 -*-
"""卡密组卷通道自测：建码 → 输码 → 生成 → 预览 → docx → zip"""
import io, json, os, sys, time, traceback
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')

import app as A
import db, redeem

redeem.ensure()
code = redeem._rand_code()
db.execute("INSERT INTO redeem_codes(code,grade,quota,status,batch,created_at) VALUES(?,?,?,?,?,?)",
           (code, '', 1, 'unused', '自测', redeem.now()))
row = db.q1('SELECT * FROM redeem_codes WHERE code=?', (code,))
print('测试码:', code, 'id=', row['id'])

cl = A.app.test_client()

r = cl.get('/redeem')
print('GET /redeem', r.status_code, len(r.data))

r = cl.post('/redeem', data={'code': code.lower().replace('-', ' ')})
print('POST /redeem', r.status_code, r.headers.get('Location'))

r = cl.get('/make')
print('GET /make', r.status_code, len(r.data))
if r.status_code != 200:
    print(r.data.decode('utf-8', 'ignore')[:2000])

r = cl.get('/make/plan?grade=八年级&term=下册')
print('GET /make/plan', r.status_code, r.data.decode('utf-8')[:200])

t0 = time.time()
r = cl.post('/make/go', data={'grade': '七年级', 'term': '上册', 'subject': '数学',
                              'edition': '北师大版（深圳）',
                              'unit': '1', 'mid': '1', 'final': '1'})
dt = time.time() - t0
print('POST /make/go', r.status_code, r.headers.get('Location'), '耗时 %.1fs' % dt)
if r.status_code != 302:
    print(r.data.decode('utf-8', 'ignore')[:3000])
    sys.exit()

b = db.q1('SELECT * FROM make_batches ORDER BY id DESC LIMIT 1')
ps = db.qall('SELECT * FROM make_papers WHERE batch_id=? ORDER BY seq', (b['id'],))
print('批 %s 共 %d 份' % (b['id'], len(ps)))
print('%-46s %-6s %-4s %-5s %s' % ('标题', '类型', '题数', '分值', '难度'))
for p in ps:
    print('%-46s %-6s %-4d %-5s %s' % (p['title'], p['kind'], p['nq'], p['total_score'], p['difficulty']))

r = cl.get('/make/batch/%d' % b['id'])
print('GET batch', r.status_code, len(r.data))
if r.status_code != 200:
    print(r.data.decode('utf-8', 'ignore')[:3000])

pid = ps[0]['id']
r = cl.get('/make/paper/%d?ans=1' % pid)
print('GET paper +ans', r.status_code, len(r.data))
if r.status_code != 200:
    print(r.data.decode('utf-8', 'ignore')[:3000])

r = cl.get('/make/paper/%d/docx' % pid)
print('GET docx', r.status_code, len(r.data), r.headers.get('Content-Disposition'))

r = cl.get('/make/batch/%d/zip' % b['id'])
print('GET zip', r.status_code, len(r.data))
if r.status_code == 200:
    import zipfile
    z = zipfile.ZipFile(io.BytesIO(r.data))
    print('zip 内文件 %d 个，示例: %s' % (len(z.namelist()), z.namelist()[:2]))
else:
    print(r.data.decode('utf-8', 'ignore')[:2000])

# 越权：另一个 client 访问别人的批
print('外键核对：code 状态=', db.q1('SELECT used,status FROM redeem_codes WHERE id=?', (row['id'],)))
