# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\export\_q1845514b.png'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1200, 'height': 1000}, device_scale_factor=2)
    pg.goto('http://127.0.0.1:8000/login', wait_until='networkidle')
    pg.fill('input[name="username"]', 'web_t')
    pg.fill('input[name="password"]', 'zhycsz59')
    pg.click('button[type="submit"]')
    pg.wait_for_timeout(2000)
    print('登录后 URL', pg.url)
    pg.goto('http://127.0.0.1:8000/q/1845514', wait_until='networkidle')
    pg.wait_for_timeout(800)
    det = pg.query_selector('details')
    if det:
        det.click()
        pg.wait_for_timeout(600)
    info = pg.evaluate("""() => {
      const out = [];
      document.querySelectorAll('img').forEach(im => {
        const r = im.getBoundingClientRect();
        out.push({src: im.getAttribute('src'), nat: im.naturalWidth + 'x' + im.naturalHeight,
                  box: Math.round(r.width) + 'x' + Math.round(r.height),
                  disp: getComputedStyle(im).display, cls: im.className});
      });
      return out;
    }""")
    print('URL', pg.url)
    print('图片', info)
    pg.screenshot(path=OUT, full_page=True)
    b.close()
print('截图', OUT)
