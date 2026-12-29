"""生成 #1294128 配图修复的前后对照图（真实渲染，走 app.render_q）。"""
import sys, sqlite3, json, re, os, asyncio
sys.path.insert(0, r"E:\jin\netclass")
import app

app.app.config["SERVER_NAME"] = "127.0.0.1:8000"
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"


def to_file(html):
    def rep(m):
        p = m.group(0)
        p = p.replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')
        return p
    return re.sub(r'src="/media/[^"]*"', rep, html)


def build():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    blocks = []
    with app.app.test_request_context("/"):
        # 修复前
        old_127 = "下列二次根式中，与  是同类二次根式的是（）"
        old_127_opts = ["【IMG:p27747_009.wmf】 【IMG:p27747_010.png】",
                        "【IMG:p27747_011.wmf】 【IMG:p27747_012.png】",
                        "【IMG:p27747_013.wmf】", "【IMG:p27747_014.wmf】"]
        old_128 = "如图所示的图象分别给出了x与y的对应关系，其中表示y是x的函数的是（） 【IMG:p27747_008.wmf】"
        blocks.append(("修复前", [
            ("#1294127", old_127, old_127_opts, 27747),
            ("#1294128", old_128, [f"【IMG:p27747_01{i}.png】" for i in range(5, 9)], 27747),
        ]))
        rows = []
        for q in (1294127, 1294128):
            r = c.execute("SELECT * FROM questions WHERE id=?", (q,)).fetchone()
            rows.append(("#%d" % q, r["stem"], json.loads(r["options"] or "[]"), r["resource_id"]))
        blocks.append(("修复后", rows))

    parts = []
    for title, items in blocks:
        inner = ""
        with app.app.test_request_context("/"):
            for qid, stem, opts, rid in items:
                sh = to_file(app.render_q(stem, rid))
                oh = "".join(
                    '<div class="opt"><b>%s</b> %s</div>' % ("ABCD"[i], to_file(app.render_q(o, rid, opt=True)))
                    for i, o in enumerate(opts))
                inner += f'<div class="card"><div class="qid">{qid}</div><div class="stem">{sh}</div>{oh}</div>'
        parts.append(f'<div class="col"><h2>{title}</h2>{inner}</div>')

    html = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:24px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:16px;color:#222}
.wrap{display:flex;gap:20px;align-items:flex-start}
.col{flex:1;background:#fff;border-radius:10px;padding:16px 18px;box-shadow:0 1px 4px rgba(0,0,0,.08)}
h2{margin:0 0 14px;font-size:17px;color:#1a56c4;border-bottom:2px solid #e6eefb;padding-bottom:8px}
.card{margin-bottom:16px;padding-bottom:14px;border-bottom:1px dashed #e3e6ea}
.qid{font-size:12px;color:#8a94a6;margin-bottom:6px}
.stem{line-height:1.9}
.opt{margin:6px 0 6px 18px;line-height:1.6}
img.q-img{vertical-align:middle}
</style><div class="wrap">%s</div>""" % "".join(parts)
    p = r"E:\jin\netclass\data\export\_fix_compare.html"
    open(p, "w", encoding="utf-8").write(html)
    return p


async def shot(html_path):
    from playwright.async_api import async_playwright
    out = r"E:\jin\netclass\data\export\配图错配_修复前后.png"
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1180, "height": 900}, device_scale_factor=2)
        await pg.goto("file:///" + html_path.replace("\\", "/"))
        await pg.wait_for_timeout(1200)
        el = await pg.query_selector(".wrap")
        await el.screenshot(path=out)
        await b.close()
    return out


if __name__ == "__main__":
    p = build()
    print(asyncio.run(shot(p)))
