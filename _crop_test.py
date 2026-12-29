# -*- coding: utf-8 -*-
u"""区域裁剪验收：接口 + 图 + 退整页兜底"""
import sys, time, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import app as A

c = A.app.test_client()
db = sqlite3.connect(r'data\app.db'); db.row_factory = sqlite3.Row
t = db.execute("SELECT id FROM users WHERE role IN ('teacher','admin') LIMIT 1").fetchone()
with c.session_transaction() as s:
    s['uid'] = t['id'] if t else 1

ok = []
# 1) 有裁剪图的题（双栏选项题）
r = c.get('/qc/review/locate?qid=412')
d = r.get_json() or {}
ok.append(('locate 200', r.status_code == 200))
ok.append(('返回 crop', bool(d.get('crop'))))
ok.append(('crop 指向 /qc/review/crop', '/qc/review/crop/' in (d.get('crop') or {}).get('url', '')))
if d.get('crop'):
    r2 = c.get(d['crop']['url'])
    n = len(r2.get_data())
    ok.append(('裁剪图 200', r2.status_code == 200))
    ok.append(('裁剪图 image/png', r2.headers.get('Content-Type') == 'image/png'))
    ok.append(('裁剪图非空(%d bytes)' % n, n > 800))
    # 尺寸应明显小于整页
    r3 = c.get('/qc/review/page/%d/%d.png' % (412 and 40344, d['pages'][0]))
    ok.append(('裁剪图小于整页(%d vs %d)' % (n, len(r3.get_data())), n < len(r3.get_data()) * 0.85))

# 2) 应退回整页的题（题干一行、算式在别处）
r = c.get('/qc/review/locate?qid=2152')
d2 = r.get_json() or {}
ok.append(('2152 不给裁剪（退整页）', d2.get('crop') is None))
ok.append(('2152 仍有页码', bool(d2.get('pages'))))

# 3) 题目页 JS 走裁剪图
html = c.get('/q/412').get_data(as_text=True)
ok.append(('q_view 含 crop 分支', 'd.crop && d.crop.url' in html))

print()
for k, v in ok:
    print(('  PASS  ' if v else '  FAIL  ') + k)
print()
print('全部通过' if all(v for _, v in ok) else '有失败项')
