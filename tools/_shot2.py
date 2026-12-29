import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app as A, db, redeem
code = redeem._rand_code()
db.execute("insert into redeem_codes(code,grade,quota,status,batch,created_at) values(?,?,3,'unused','演示',?)", (code, '', redeem.now()))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1180, 'height': 1400}, device_scale_factor=2)
    pg.goto('http://127.0.0.1:8000/redeem', wait_until='networkidle')
    pg.fill('input[name=code]', code)
    pg.click('button[type=submit]')
    pg.wait_for_load_state('networkidle')
    pg.click('#go')
    pg.wait_for_selector('text=已生成', timeout=90000)
    pg.wait_for_load_state('networkidle')
    pg.screenshot(path=r'E:\jin\netclass\data\export\_UI_结果页.png', full_page=False)
    print('结果页 ok', pg.title())
    b.close()
