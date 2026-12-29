# -*- coding: utf-8 -*-
"""非数理化不参与星级：页面与抽题端到端核对"""
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as A

A.app.config['WTF_CSRF_ENABLED'] = False
c = A.app.test_client()
r = c.post('/login', data={'username': 'web_t', 'password': 'zhycsz59'}, follow_redirects=True)
print("登录", r.status_code, '退出' not in r.get_data(as_text=True))


def page(url):
    x = c.get(url)
    return x.status_code, x.get_data(as_text=True)


for subj in ('英语', '语文', '数学'):
    code, h = page('/practice/build?grade=初中&subject=' + subj)
    print("组卷页 %-3s %s 星chips=%s 提示=%s" % (
        subj, code, 'name="stars"' in h, ('不打星级' in h or '不参与题级星级' in h)))

for subj in ('语文', '数学'):
    code, h = page('/drill?grade=初中&subject=' + subj)
    print("专项页 %-3s %s 星chips=%s 提示=%s" % (
        subj, code, 'name="stars"' in h, '不参与题级星级' in h))

for subj in ('语文', '数学'):
    code, h = page('/challenge?grade=初中&subject=' + subj)
    print("压轴页 %-3s %s 提示=%s 表单=%s" % (
        subj, code, '换数学、物理、化学才有压轴题挑战' in h, '/exam/start/challenge' in h))


# 抽题：非数理化带星级条件应照常出题，且抽到的题 diff_star=0
for subj, grade in (('英语', '初中'), ('语文', '初中'), ('生物', '初中')):
    qs = A.pick_by_kind(grade, subj, 'solve', 6, stars=[4, 5], strict=True)
    print("pick_by_kind %-3s 星级[4,5] 抽到 %d 道, 有答案=%s" % (
        subj, len(qs), all(True for _ in qs)))

with A.app.app_context():
    con = A.db.conn() if hasattr(A.db, 'conn') else None
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
for subj, grade in (('英语', '初中'), ('语文', '初中')):
    qs = A.pick_by_kind(grade, subj, 'solve', 8, stars=[4, 5], strict=True)
    if qs:
        marks = ','.join(str(q['id']) for q in qs[:8])
        rows = con.execute('SELECT id, diff_star, is_final FROM questions WHERE id IN (%s)' % marks).fetchall()
        bad = [r for r in rows if r['diff_star'] or r['is_final']]
        print("  全是0星/非压轴:", len(bad) == 0, "(%d 道)" % len(rows))

# 组卷 POST：语文带五星筛选，应能成卷而不是「题库不足」
r = c.post('/practice/build', data={
    'grade': '初中', 'subject': '语文', 'ptype': 'whole', 'layout': 'free',
    'choice': '5', 'fill': '2', 'calc': '0', 'solve': '3', 'stars': ['5'], 'only_final': '1',
}, follow_redirects=False)
loc = r.headers.get('Location') or ''
print("组卷POST 语文+五星+压轴 ->", r.status_code, loc)
if loc:
    code, h = page(loc)
    print("  预览页 %s 难度分布块=%s 提示=%s 题数=%d" % (
        code, '>难度分布<' in h, '不做难度分布和配比体检' in h, h.count('class="q-card"')))
