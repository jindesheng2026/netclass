# -*- coding: utf-8 -*-
"""星级/压轴组卷端到端自测：GET 页面 → POST 带 stars → 查草稿卷实际抽到的题星级。"""
import sys, json, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845

r = c.get('/practice/build?grade=初中&subject=化学')
print('GET 组卷页', r.status_code, len(r.data), '含星级块', '题级难度'.encode() in r.data)

def build(extra):
    data = {'grade': '初中', 'subject': '化学', 'layout': 'exam',
            'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4', 'ptype': 'whole'}
    data.update(extra)
    r = c.post('/practice/build', data=data, follow_redirects=False)
    loc = r.headers.get('Location', '')
    return r.status_code, loc

for tag, extra in [('四星+五星', {'stars': ['4', '5']}),
                   ('只出压轴', {'only_final': '1'}),
                   ('一星', {'stars': ['1']}),
                   ('不限', {})]:
    d = {'grade': '初中', 'subject': '化学', 'layout': 'exam',
         'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4', 'ptype': 'whole'}
    d.update(extra)
    r = c.post('/practice/build', data=d, follow_redirects=False)
    loc = r.headers.get('Location', '')
    if '/practice/draft/' not in loc:
        print(tag, r.status_code, 'LOC', loc[:90])
        continue
    did = int(loc.rstrip('/').split('/')[-1])
    row = A.db.q1('SELECT question_ids, config FROM paper_drafts WHERE id=?', (did,))
    ids = json.loads(row['question_ids'])
    qs = A.db.qall('SELECT id, diff_star, is_final, diff_score FROM questions WHERE id IN (%s)'
                   % ','.join('?' * len(ids)), ids)
    st = {}
    for q in qs:
        st[q['diff_star']] = st.get(q['diff_star'], 0) + 1
    fin = sum(q['is_final'] or 0 for q in qs)
    cfg = json.loads(row['config'])
    print('%-8s 草稿#%d %2d题 星级%s 压轴%d cfg=%s' % (
        tag, did, len(ids), dict(sorted(st.items())), fin,
        {k: cfg.get(k) for k in ('stars', 'final_only') if k in cfg}))
    A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
