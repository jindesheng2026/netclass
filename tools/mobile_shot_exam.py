# -*- coding: utf-8 -*-
"""手机视口下截答题页（考试/预览）与错题本，检查题图与选项的可用性"""
import os, sqlite3
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\mobile'
BASE = 'http://127.0.0.1:8000'
db = sqlite3.connect(r'E:\jin\netclass\data\app.db')
row = db.execute("select id, status, title from exams order by id desc limit 1").fetchone()
eid = row[0]
print('用考试 id=%s status=%s %s' % (eid, row[1], row[2][:20]))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True)
    opts = dict(p.devices['iPhone 13']); opts['device_scale_factor'] = 1
    ctx = b.new_context(**opts)
    pg = ctx.new_page()
    pg.goto(BASE + '/login')
    pg.fill('input[name=username]', 'teacher')
    pg.fill('input[name=password]', 'teacher123')
    pg.click('button[type=submit]')
    pg.wait_for_load_state('networkidle')
    for name, path in [('exam', '/exam/%d' % eid), ('mistakes', '/mistakes'), ('library', '/library')]:
        pg.goto(BASE + path)
        pg.wait_for_load_state('networkidle')
        pg.screenshot(path=os.path.join(OUT, name + '.png'), full_page=False)
        w = pg.evaluate('document.documentElement.scrollWidth')
        # 检查题图是否超出视口
        over = pg.evaluate("""() => {
            const W = document.documentElement.clientWidth, r = [];
            document.querySelectorAll('img').forEach(im => {
              const b = im.getBoundingClientRect();
              if (b.width > W + 1) r.push([im.className, Math.round(b.width), (im.src||'').slice(-30)]);
            });
            return r.slice(0, 5);
        }""")
        print('%-9s 滚动宽=%s 超宽图=%s' % (name, w, over))
    b.close()
