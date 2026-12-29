# -*- coding: utf-8 -*-
"""补测：知识点带出、降级提示、专项预览页体检截图。"""
import sys, os, json, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845

tops = A.topic_options('初中', '化学')
print('化学前 3 个知识点:', tops[:3])
tp = tops[0][0]
A.db.execute("DELETE FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")
c.post('/drill/template/save', data={'grade': '初中', 'subject': '化学', 'topic': tp, 'count': '10',
                                     'tpl_name': '化学·%s' % tp[:8]})
t = A.db.q1("SELECT * FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")
html = c.get('/drill?tpl=%d' % t['id']).get_data(as_text=True)
print('知识点带出选中:', 'value="%s" selected' % tp in html)

# 降级：小学英语五星 30 题（大概率不够）
r = c.post('/exam/start/drill', data={'grade': '小学', 'subject': '英语', 'topic': '', 'count': '30',
                                      'stars': ['5']}, follow_redirects=True)
body = r.get_data(as_text=True)
msgs = re.findall(r'按「[^」]+」只找到 \d+ 道[^<]*', body)
print('降级提示:', msgs[:2])
did = int(r.request.path.rstrip('/').split('/')[-1]) if '/practice/draft/' in r.request.path else None
print('草稿:', did)
if did:
    d = A.db.q1('SELECT * FROM paper_drafts WHERE id=?', (did,))
    rows = [A.db.q1('SELECT id,diff_star FROM questions WHERE id=?', (i,)) for i in json.loads(d['question_ids'])]
    print('  题数 %d 星级 %s' % (len(rows), sorted(set(x['diff_star'] for x in rows))))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1180, "height": 900})
        pg.goto(B + "/login")
        pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
        pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
        pg.goto(B + "/practice/draft/%d" % did); pg.wait_for_load_state("networkidle")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(out, "_drill_preview.png"))
        print('  体检:', pg.inner_text("body")[:200].replace("\n", " | ")[:200])
        b.close()
    A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
A.db.execute("DELETE FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")
print('done')
