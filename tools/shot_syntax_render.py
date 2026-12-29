"""渲染本轮语法位候选的几道题，检查插图后是否变巨图。"""
import sys, sqlite3, re, asyncio
sys.path.insert(0, r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"

QIDS = [1285002, 1387815, 1339375, 1293185]


def fix(h):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', h)


def build():
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
    out = ""
    with app.app.test_request_context("/"):
        for q in QIDS:
            r = c.execute("SELECT stem,resource_id FROM questions WHERE id=?", (q,)).fetchone()
            html = fix(app.render_q(r["stem"], r["resource_id"]))
            out += f'<div class="row"><div class="qid">#{q} 资源{r["resource_id"]}</div><div class="cell">{html}</div></div>'
    page = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:20px;background:#f4f6f8;font-family:"Microsoft YaHei";font-size:15px;line-height:1.9}
.row{background:#fff;border-radius:8px;padding:10px 16px;margin-bottom:12px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.qid{font-size:12px;color:#1a56c4;font-weight:bold;margin-bottom:6px}
</style>""" + out
    p = r"E:\jin\netclass\data\export\_syntax_render.html"
    open(p, "w", encoding="utf-8").write(page)
    return p


async def shot(p):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 940, "height": 900}, device_scale_factor=2)
        await pg.goto("file:///" + p.replace("\\", "/"))
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=r"E:\jin\netclass\data\export\顺移候选_渲染检查.png", full_page=True)
        await b.close()


if __name__ == "__main__":
    asyncio.run(shot(build()))
    print("ok")


