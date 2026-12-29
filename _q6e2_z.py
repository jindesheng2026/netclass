import sys
sys.path.insert(0, r"E:\jin\netclass")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": 500, "height": 300}, device_scale_factor=4)
    pg.goto("file:///E:/jin/netclass/data/export/_q6e2_preview.html")
    pg.wait_for_timeout(500)
    cards = pg.query_selector_all(".card")
    c = cards[1]
    bb = c.bounding_box()
    # 卡片2 修复后 stem 大约在中部
    pg.screenshot(path=r"E:\jin\netclass\data\export\_q6e2_zoom.png",
                  clip={"x": 0, "y": bb["y"] + bb["height"] * 0.55, "width": 500, "height": 90}, full_page=True)
    br.close()
print("ok")
