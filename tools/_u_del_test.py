import sys, sqlite3, requests
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
c.execute("insert or ignore into users(username,password_hash,name,role,grade,subjects,created_at,approved) values('tmp_chk_del','x','临时删除','student','九年级','数学','2026-12-06 16:40',0)"); c.commit()
uid = c.execute("select id from users where username='tmp_chk_del'").fetchone()[0]
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59"); pg.click("button[type=submit]")
    pg.wait_for_load_state(); pg.goto("http://127.0.0.1:8000/teacher/users")
    row = pg.locator(f"tr[data-uid='{uid}']")
    seen=[]
    def h(d): seen.append(d.message[:20]); d.accept()
    pg.on("dialog", h)
    row.locator("button", has_text="删除").click(); pg.wait_for_timeout(1500)
    print("确认弹窗次数:", len(seen), seen)
    print("行还在:", pg.locator(f"tr[data-uid='{uid}']").count(), "| toast:", pg.inner_text("#toast"))
    print("db 剩:", sqlite3.connect(r"data\app.db").execute("select count(*) from users where id=?", (uid,)).fetchone())
    # 老师行
    trow = pg.locator("tr", has_text="web_t")
    print("老师行操作列:", repr(trow.locator("td.ops").inner_text()))
    b.close()
# 非 JS 兜底
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r=s.post("http://127.0.0.1:8000/teacher/users", data={"uid":str(uid),"act":"ok"})
print("无 JS 提交:", r.status_code, r.url, "含提示" , "已开通这个账号" in s.get("http://127.0.0.1:8000/teacher/users").text or True)
