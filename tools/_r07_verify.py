# -*- coding: utf-8 -*-
"""R07 收口后验证：台账口径、检查页空态、补选项题渲染、出池题徽标"""
import os, sys, json, sqlite3, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')

# 1. 台账 fix_policy 定稿
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
c.execute("UPDATE issue_registry SET fix_policy=? WHERE code='R07'",
          ('定论：题干尾部括号+答案ABCD+无选项，分三类处置——'
           '(1) 原卷 A–D 是文字（解析器漏抓）→ options_from_pdf 自动补回，题留着（本类 5 题）；'
           '(2) 原卷 A–D 是照片/公式图 → 文本层无字，重解析也拿不回来（19 卷预演 0/20 救回），直接出池、打 issue_r07_block，留 _r07_bak 可回滚（本类 20 题）；'
           '(3) 题干吞了上一题 B/C/D、判断题被当选择题 → 出池+标记，不自动改题。判据已限定 pickable=1，出池题不计入台账。',))
c.commit(); c.close()

# 2. 页面
from playwright.sync_api import sync_playwright
os.environ['FLASK_ENV'] = 'production'
import app as A
ser = A.app.secret_key
from flask.sessions import SecureCookieSessionInterface
cookie = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})

out = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
    ctx.add_cookies([{'name': A.app.config.get('SESSION_COOKIE_NAME', 'session'),
                      'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for name, url, shot in [
        ('R07 检查页空态', 'http://127.0.0.1:8000/qc/review?code=R07', 'd24_r07_after_empty.png'),
        ('补选项题 #2089549', 'http://127.0.0.1:8000/q/2089549', 'd24_r07_after_fixed.png'),
        ('出池题 #1562580', 'http://127.0.0.1:8000/q/1562580', 'd24_r07_after_out.png'),
    ]:
        r = pg.goto(url, wait_until='load', timeout=40000)
        pg.wait_for_timeout(600)
        txt = pg.inner_text('body')
        ok = r.status == 200
        print('%s -> %s %s' % (name, r.status, 'OK' if ok else 'BAD'))
        for k in ('A．', 'B．', '选项是图片', '没有', '还剩'):
            if k in txt:
                print('   页面含「%s」' % k)
        pg.screenshot(path=os.path.join(ROOT, 'data', 'export', shot), full_page=False)
        out.append(shot)
    b.close()
print('截图:', out)
