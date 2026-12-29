import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
c.execute("update users set approved=0, approved_at=null, disabled=0, disabled_at=null where id=893"); c.commit()
c.execute("insert or ignore into users(username,password_hash,name,role,grade,subjects,created_at,approved) values('demo_stu','x','示例学员','student','八年级','物理','2026-12-06 16:45',0)"); c.commit()
uid = c.execute("select id from users where username='demo_stu'").fetchone()[0]
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1280,"height":720})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59"); pg.click("button[type=submit]")
    pg.wait_for_load_state(); pg.goto("http://127.0.0.1:8000/teacher/users")
    row = pg.locator(f"tr[data-uid='{uid}']")
    row.locator("button", has_text="开通").click(); pg.wait_for_timeout(700)
    pg.screenshot(path=r"data\export\_users_done.png")
    b.close()
c.execute("delete from users where username in ('demo_stu','tmp_chk_one')"); c.commit()
print("清理后剩余临时账号:", c.execute("select count(*) from users where username like 'tmp_chk%' or username='demo_stu'").fetchone())
print("893 approved:", c.execute("select approved from users where id=893").fetchone())
print("待确认:", c.execute("select id,username,approved from users where role!='teacher' and coalesce(approved,0)=0").fetchall())
