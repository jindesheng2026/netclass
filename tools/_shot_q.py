# -*- coding: utf-8 -*-
"""登录后截 /q/1845514，看图片到底显不显示"""
from playwright.sync_api import sync_playwright
from PIL import Image

OUT = r'E:\jin\netclass\data\export\_q1845514.png'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1200, 'height': 900}, device_scale_factor=2)
    pg.goto('http://127.0.0.1:8000/login', wait_until='networkidle')
    pg.fill('input[name="username"]', 'teacher')
    pg.fill('input[name="password"]', 'teacher123')
    pg.click('button[type="submit"]')
    pg.wait_for_timeout(1500)
    pg.goto('http://127.0.0.1:8000/q/1845514', wait_until='networkidle')
    pg.wait_for_timeout(800)
    # 展开解析
    det = pg.query_selector('details')
    if det:
        det.click()
        pg.wait_for_timeout(500)
    # 检查图片元素的实际渲染尺寸与是否加载成功
    info = pg.evaluate("""() => {
      const out = [];
      document.querySelectorAll('img').forEach(im => {
        out.push({src: im.getAttribute('src'), w: im.naturalWidth, h: im.naturalHeight,
                  cw: im.clientWidth, ch: im.clientHeight, cls: im.className});
      });
      return out;
    }""")
    print('页面图片', info)
    pg.screenshot(path=OUT, full_page=True)
    b.close()
print('截图', OUT, Image.open(OUT).size)
