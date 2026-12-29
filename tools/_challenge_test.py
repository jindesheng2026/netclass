# -*- coding: utf-8 -*-
"""压轴题页改造自测 + 路由冒烟。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845

for sub in ('数学', '化学', '物理'):
    r = c.get('/challenge?grade=初中&subject=%s' % sub)
    txt = r.get_data(as_text=True)
    import re
    m = re.search(r'(\d+)\s*道', txt)
    print('GET /challenge 初中%s -> %s  %s' % (sub, r.status_code, (m.group(0) if m else '')[:20]))

r = c.post('/exam/start/challenge', data={'grade': '初中', 'subject': '化学', 'count': '12'},
           follow_redirects=False)
loc = r.headers.get('Location', '')
print('POST 压轴挑战 ->', r.status_code, loc[:40])
if '/practice/draft/' in loc:
    did = int(loc.rstrip('/').split('/')[-1])
    row = A.db.q1('SELECT question_ids, config FROM paper_drafts WHERE id=?', (did,))
    ids = json.loads(row['question_ids'])
    qs = A.db.qall('SELECT id, is_final, diff_star FROM questions WHERE id IN (%s)' % ','.join('?' * len(ids)), ids)
    print('  卷内 %d 题，压轴 %d 道，星级 %s' % (
        len(ids), sum(q['is_final'] or 0 for q in qs),
        dict(sorted({q['diff_star']: 0 for q in qs}.items()))))
    print('  cfg =', row['config'])
    A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))

# 路由冒烟
rules = [r for r in A.app.url_map.iter_rules() if 'GET' in r.methods and '<' not in r.rule
         and r.rule not in ('/logout', '/static/<path:filename>')]
bad = []
for r0 in rules:
    try:
        rr = c.get(r0.rule)
        if rr.status_code >= 500:
            bad.append((r0.rule, rr.status_code))
    except Exception as e:
        bad.append((r0.rule, str(e)[:60]))
print('冒烟 %d 个无参路由，异常 %d 个' % (len(rules), len(bad)))
for b in bad:
    print('  ', b)
