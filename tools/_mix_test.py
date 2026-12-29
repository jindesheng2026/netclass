# -*- coding: utf-8 -*-
"""难度配比（7:2:1 等）自测：看每段抽到的星级是否按档位分布。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845


def run(tag, extra, base=None):
    d = {'grade': '初中', 'subject': '化学', 'layout': 'exam',
         'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4', 'ptype': 'whole'}
    if base:
        d.update(base)
    d.update(extra)
    r = c.post('/practice/build', data=d, follow_redirects=False)
    loc = r.headers.get('Location', '')
    if '/practice/draft/' not in loc:
        print(tag, r.status_code, loc[:80])
        return
    did = int(loc.rstrip('/').split('/')[-1])
    row = A.db.q1('SELECT question_ids, config FROM paper_drafts WHERE id=?', (did,))
    ids = json.loads(row['question_ids'])
    qs = A.db.qall('SELECT id, diff_star, qtype FROM questions WHERE id IN (%s)' % ','.join('?' * len(ids)), ids)
    by = {}
    for q in qs:
        by.setdefault(q['qtype'], []).append(q['diff_star'])
    cfg = json.loads(row['config'])
    print('%-16s %s' % (tag, {k: sorted(v) for k, v in by.items()}))
    print('%-16s cfg.mix=%s' % ('', cfg.get('mix')))
    A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))


run('配比 7:2:1', {'mix': '721'})
run('配比 8:2:0', {'mix': '820'})
run('配比 3:4:3', {'mix': '343'})
run('配比+星级 冲突', {'mix': '721', 'stars': ['5']})
run('自由配题 7:2:1', {'mix': '721', 'layout': 'free', 'choice': '10', 'fill': '6', 'calc': '2', 'solve': '7'})
