# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM users WHERE username='dl_probe_shot'"); c.commit()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1280,"height":700})
    pg.goto(B+"/login")
    pg.evaluate("""async () => {
      const d = new FormData();
      d.append('username','dl_probe_shot'); d.append('password','probe123456');
      d.append('name','待审学员'); d.append('grade','八年级'); d.append('role','student');
      await fetch('/register', {method:'POST', body:d});
    }""")
    pg.goto(B+"/login")
    pg.fill("input[name=username]","dl_probe_shot"); pg.fill("input[name=password]","probe123456")
    pg.click("button[type=submit]"); pg.wait_for_load_state()
    pg.goto(B+"/paper/738828"); pg.wait_for_load_state(); pg.wait_for_timeout(400)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_dl_block_paper3.png")
    pg.goto(B+"/library"); pg.wait_for_load_state(); pg.wait_for_timeout(400)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_dl_block_lib3.png")
    b.close()
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("UPDATE users SET approved=1 WHERE username='dl_probe_shot'"); c.commit()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1280,"height":700})
    pg.goto(B+"/login")
    pg.fill("input[name=username]","dl_probe_shot"); pg.fill("input[name=password]","probe123456")
    pg.click("button[type=submit]"); pg.wait_for_load_state()
    pg.goto(B+"/paper/738828"); pg.wait_for_load_state(); pg.wait_for_timeout(400)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_dl_ok_paper.png")
    b.close()
c.execute("DELETE FROM users WHERE username='dl_probe_shot'"); c.commit()
print("ok 用户数", c.execute("SELECT COUNT(*) FROM users").fetchone()[0])
