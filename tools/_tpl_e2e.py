# -*- coding: utf-8 -*-
"""卷型端到端：用卷型设置真组卷 + 页面点按钮保存。"""
import sys, os, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
row = A.db.q1("SELECT * FROM paper_templates WHERE user_id=845 AND subject='化学' ORDER BY id LIMIT 1")
cfg = json.loads(row['config'])
print('卷型:', row['name'], cfg)

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
# 1) 用卷型设置组卷
data = {'grade': row['grade'], 'subject': row['subject'], 'layout': cfg['layout'],
        'mix': cfg['mix'], 'ptype': 'whole'}
data.update({k: str(v) for k, v in cfg['quota'].items()})
r = c.post('/practice/build', data=data, follow_redirects=False)
did = int(r.headers['Location'].rstrip('/').split('/')[-1])
d = A.db.q1('SELECT * FROM paper_drafts WHERE id=?', (did,))
qs = json.loads(d['question_ids'])
kinds = {}
for qid in qs:
    k = A.db.q1('SELECT qtype FROM questions WHERE id=?', (qid,))['qtype']
    kinds[k] = kinds.get(k, 0) + 1
print('组卷: %d 题, 题型 %s, 满分 %s' % (len(qs), kinds, d['total_score'] if 'total_score' in d.keys() else '?'))
dcfg = json.loads(d['config'])
print('  cfg mix=%s mix_kinds=%s custom=%s' % (dcfg.get('mix'), dcfg.get('mix_kinds'), dcfg.get('custom')))

# 2) 页面点「存成我的卷型」
n0 = A.db.q1('SELECT COUNT(*) c FROM paper_templates WHERE user_id=845')['c']
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/practice/build?tpl=%d" % row['id']); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(300)
    pg.fill("input[name=tpl_name]", "初三化学 · 8题选择题")
    pg.click("button:has-text('存成我的卷型')")
    pg.wait_for_load_state("networkidle")
    body = pg.inner_text("body")
    print('flash:', '已存成卷型' in body, '| 新胶囊:', '初三化学 · 8题选择题' in body)
    pg.locator("div.card").first.screenshot(path=os.path.join(out, "_tpl_saved.png"))
    b.close()
n1 = A.db.q1('SELECT COUNT(*) c FROM paper_templates WHERE user_id=845')['c']
print('卷型数 %d -> %d' % (n0, n1))
A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
print('done')


