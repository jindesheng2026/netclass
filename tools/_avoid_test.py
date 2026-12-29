# -*- coding: utf-8 -*-
"""避重 + 换题守考点 自测。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
# 清掉测试账号旧草稿，保证起点干净
A.db.execute("DELETE FROM paper_drafts WHERE user_id=845")

BASE = {'grade': '初中', 'subject': '化学', 'layout': 'exam',
        'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4', 'ptype': 'whole'}


def build():
    r = c.post('/practice/build', data=BASE, follow_redirects=False)
    did = int(r.headers['Location'].rstrip('/').split('/')[-1])
    row = A.db.q1('SELECT question_ids FROM paper_drafts WHERE id=?', (did,))
    return did, set(json.loads(row['question_ids']))


a, sa = build()
b, sb = build()
d, sd = build()
print('三张卷题数: %d / %d / %d' % (len(sa), len(sb), len(sd)))
print('1↔2 重叠: %d 道' % len(sa & sb))
print('2↔3 重叠: %d 道' % len(sb & sd))
print('1↔3 重叠: %d 道' % len(sa & sd))

# 换题守考点：拿第一张卷的第 1 题，换之前记考点，换之后看是否同类
ids = json.loads(A.db.q1('SELECT question_ids FROM paper_drafts WHERE id=?', (a,))['question_ids'])
old = A.db.q1('SELECT id, qtype, points FROM questions WHERE id=?', (ids[0],))
tag = A._main_tag(old)
r = c.post('/practice/draft/%d/swap' % a, data={'pos': '0'}, follow_redirects=False)
new_ids = json.loads(A.db.q1('SELECT question_ids FROM paper_drafts WHERE id=?', (a,))['question_ids'])
new = A.db.q1('SELECT id, qtype, points FROM questions WHERE id=?', (new_ids[0],))
print('\n换题: %s → %s' % (old['id'], new['id']))
print('  原考点标签 %s，主考点 %r' % (json.loads(old['points'] or '[]')[:4], tag))
print('  新考点标签 %s' % json.loads(new['points'] or '[]')[:4])
print('  同考点命中:', tag and tag in (new['points'] or ''))
print('  同题型:', old['qtype'] == new['qtype'])

for x in (a, b, d):
    A.db.execute('DELETE FROM paper_drafts WHERE id=?', (x,))
print('\n已清理测试草稿')
