import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1180, 'height': 1250}, device_scale_factor=2)
    pg.goto('http://127.0.0.1:8000/login', wait_until='networkidle')
    pg.fill('input[name=username]', 'teacher')
    pg.fill('input[name=password]', 'teacher123')
    pg.click('button[type=submit]')
    pg.wait_for_load_state('networkidle')
    pg.goto('http://127.0.0.1:8000/teacher', wait_until='networkidle')
    pg.screenshot(path=r'E:\jin\netclass\data\export\_UI_老师页.png', full_page=False)
    print('ok', pg.title())
    b.close()
