import sys, sqlite3, time
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
def setk(k,v):
    c.execute("insert into settings(key,value) values(?,?) on conflict(key) do update set value=excluded.value",(k,str(v)))
setk('warm_running','1'); setk('warm_done','37'); setk('warm_target','55'); setk('warm_q_gain','812')
setk('warm_current','八年级物理下册期中卷（扫描版）.pdf'); setk('warm_heartbeat', time.time()); setk('warm_mode','stem_pdf_rest')
c.commit(); c.close()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1400,"height":1000})
    pg.goto("http://127.0.0.1:8000/login"); pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59"); pg.click("button[type=submit]")
    pg.wait_for_load_state(); pg.goto("http://127.0.0.1:8000/teacher"); pg.wait_for_timeout(800)
    card = pg.locator("div.card", has_text="题库建设").first
    print("运行态按钮禁用数:", card.locator("button[data-warm][disabled]").count(), "/ 8")
    print("进度行:", pg.inner_text("#warmLine"))
    print("进度条:", pg.eval_on_selector("#warmBar","e=>[e.value,e.max,getComputedStyle(e).display]"))
    card.screenshot(path=r"data\export\_build_card_run.png")
    # 取消运行态后应自动刷新
    c = sqlite3.connect(r"data\app.db"); c.execute("update settings set value='0' where key='warm_running'"); c.execute("update settings set value=? where key='warm_finished'",(time.strftime('%H:%M:%S'),)) ; c.commit(); c.close()
    pg.wait_for_timeout(6500)
    print("刷新后进度行:", pg.inner_text("#warmLine")[:60])
    b.close()
