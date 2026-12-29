import sys, os, re
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app as A, db, redeem
cl = A.app.test_client()
# 取一个还没用的码
r = db.q1("select * from redeem_codes where status='unused' order by id limit 1")
if not r:
    code = redeem._rand_code()
    db.execute("insert into redeem_codes(code,grade,quota,status,batch,created_at) values(?,?,1,'unused','演示',?)", (code, '', redeem.now()))
    r = db.q1('SELECT * FROM redeem_codes WHERE code=?', (code,))
with cl.session_transaction() as ss:
    ss['rk'] = r['id']
p = cl.get('/make')
print('GET /make', p.status_code, len(p.data))
h = p.data.decode('utf-8')
for key in ('整套试卷生成', 'form-grid', 'row2', 'chk', '本册单元', '预计生成'):
    print('  含', key, key in h)
if p.status_code != 200:
    print(h[:1500])
q = cl.post('/make/go', data={'grade':'七年级','term':'上册','subject':'数学','edition':'北师大版（深圳）','unit':'1','mid':'1','final':'1'}, follow_redirects=True)
print('POST /make/go', q.status_code, len(q.data))
t = q.data.decode('utf-8')
print('  含「已生成」', '已生成' in t, '| 含 card', 'class="card"' in t or 'card' in t)
m = re.search(r'已生成 (\d+) 份', t); print('  份数', m.group(1) if m else '?')
