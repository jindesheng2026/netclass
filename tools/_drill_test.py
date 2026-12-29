# -*- coding: utf-8 -*-
"""专项训练改造自测：星级/压轴筛选、避重、练型存带删、导出同口径。"""
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
A.db.execute("DELETE FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")
A.db.execute("DELETE FROM paper_drafts WHERE user_id=845 AND config LIKE '%\"drill\"%'")


def drill(form, follow=True):
    r = c.post('/exam/start/drill', data=form, follow_redirects=False)
    loc = r.headers.get('Location', '')
    m = re.search(r'/practice/draft/(\d+)', loc)
    if not m:
        return None, None, r
    did = int(m.group(1))
    d = A.db.q1('SELECT * FROM paper_drafts WHERE id=?', (did,))
    ids = json.loads(d['question_ids'])
    rows = [A.db.q1('SELECT id,diff_star,is_final FROM questions WHERE id=?', (i,)) for i in ids]
    return did, rows, r


base = {'grade': '初中', 'subject': '化学', 'topic': '', 'count': '10'}
print('== 1) 只出压轴 ==')
did, rows, r = drill(dict(base, only_final='1'))
print('  题数 %d, is_final 全 1: %s, 星级分布 %s' % (
    len(rows), all(x['is_final'] == 1 for x in rows),
    sorted(set(x['diff_star'] for x in rows))))

print('== 2) 只勾四星五星 ==')
did2, rows2, r = drill(dict(base, stars=['4', '5']))
print('  题数 %d, 星级 %s' % (len(rows2), sorted(set(x['diff_star'] for x in rows2))))

print('== 3) 只勾一星（应全是一星）==')
did3, rows3, r = drill(dict(base, stars=['1']))
print('  题数 %d, 星级 %s' % (len(rows3), sorted(set(x['diff_star'] for x in rows3))))

print('== 4) 连做两张，看是否撞题 ==')
didA, rowsA, _ = drill(dict(base, count='10'))
didB, rowsB, _ = drill(dict(base, count='10'))
sa, sb = set(x['id'] for x in rowsA), set(x['id'] for x in rowsB)
print('  A=%d B=%d 重叠=%d' % (len(sa), len(sb), len(sa & sb)))

print('== 5) 练型 存/带/删 ==')
A.db.execute("DELETE FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")
r = c.post('/drill/template/save', data={'grade': '初中', 'subject': '化学', 'topic': '',
                                         'count': '20', 'stars': ['4', '5'],
                                         'tpl_name': '化学·四五星 20题'}, follow_redirects=False)
t = A.db.q1("SELECT * FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%' ORDER BY id DESC LIMIT 1")
print('  存 ->', r.status_code, '|', t['name'], json.loads(t['config']))
html = c.get('/drill?tpl=%d' % t['id']).get_data(as_text=True)
print('  带出: 20题选中=%s 四星=%s 五星=%s 胶囊=%s' % (
    bool(re.search(r'value="20"\s+selected', html)),
    bool(re.search(r'name="stars" value="4" checked', html)),
    bool(re.search(r'name="stars" value="5" checked', html)),
    '化学·四五星 20题' in html))
# 组卷页不应看到练型
pb = c.get('/practice/build').get_data(as_text=True)
print('  组卷页不串味:', '化学·四五星 20题' not in pb)
r = c.post('/practice/template/%d/del' % t['id'], follow_redirects=False)
print('  删 ->', r.status_code, '剩余', A.db.q1("SELECT COUNT(*) c FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")['c'])

print('== 6) 导出 Word 同口径（四五星）==')
r = c.post('/export/drill?answers=0', data=dict(base, stars=['4', '5']))
print('  状态', r.status_code, '内容类型', r.headers.get('Content-Type', '')[:60], '字节', len(r.data))

print('== 7) 预览页体检出现 ==')
pg = c.get('/practice/draft/%d' % did2).get_data(as_text=True)
print('  体检块:', '卷面体检' in pg or '难度分布' in pg, '| 压轴字样:', '压轴' in pg)

for x in (did, did2, did3, didA, didB):
    A.db.execute('DELETE FROM paper_drafts WHERE id=?', (x,))
print('done')
