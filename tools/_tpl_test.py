# -*- coding: utf-8 -*-
"""我的卷型：存 / 带出 / 删，全链路自测。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
A.db.execute("DELETE FROM paper_templates WHERE user_id=845")

# 1) 存一个「九年级化学 7:2:1」
r = c.post('/practice/template/save', data={
    'grade': '初中', 'subject': '化学', 'layout': 'exam',
    'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4',
    'mix': '721', 'tpl_name': '化学·单元测 7:2:1'}, follow_redirects=False)
print('存卷型 ->', r.status_code, r.headers.get('Location'))
row = A.db.q1('SELECT * FROM paper_templates WHERE user_id=845 ORDER BY id DESC LIMIT 1')
print('  库内:', row['name'], '|', row['grade'], row['subject'])
print('  config:', row['config'])

# 2) 带出来，看表单是不是被预填
t = c.get('/practice/build?tpl=%d' % row['id']).get_data(as_text=True)
import re
val = re.search(r'name="choice"[^>]*value="(\d+)"', t)
rb = 'value="721" checked' in t
print('带出: choice=%s 配比721选中=%s' % (val.group(1) if val else '?', rb))
print('  卷型条出现:', '我的卷型' in t, '| 卷型名出现:', '化学·单元测 7:2:1' in t)

# 3) 用带出的设置直接组卷
r = c.post('/practice/build', data={'grade': '初中', 'subject': '化学', 'layout': 'exam',
                                    'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4',
                                    'mix': '721'}, follow_redirects=False)
did = int(r.headers['Location'].rstrip('/').split('/')[-1])
cfg = json.loads(A.db.q1('SELECT config FROM paper_drafts WHERE id=?', (did,))['config'])
print('组卷:', 'mix=%s' % cfg.get('mix'), '| mix_kinds=%s' % cfg.get('mix_kinds'))
A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))

# 4) 删
r = c.post('/practice/template/%d/del' % row['id'], follow_redirects=False)
print('删卷型 ->', r.status_code, '| 剩余', A.db.q1('SELECT COUNT(*) c FROM paper_templates WHERE user_id=845')['c'])
