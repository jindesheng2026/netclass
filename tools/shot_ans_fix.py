"""本轮三类清除的验收图：补回的答案 / 双空格压缩前后，出长图"""
import sys, sqlite3, re, asyncio, html as _h
sys.path.insert(0, r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"

PICK = [
    (617720, "doc 卷·语文简答"),
    (453016, "docx 卷·算式填答"),
    (751458, "pdf 卷·重印内联"),
    (24889, "doc 卷·判断题"),
    (201925, "pdf 卷·判断题"),
]
TWO_SPACE = [1222859, 1224863]


def fix(h):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', h)


def build():
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
    rows = ""
    with app.app.test_request_context("/"):
        rows += '<h3>一、本轮从原卷补回的答案</h3>'
        for qid, tag in PICK:
            r = c.execute("select stem,answer,qtype,resource_id from questions where id=?", (qid,)).fetchone()
            if not r:
                continue
            ans = _h.escape((r["answer"] or "").strip()).replace("\n", "<br>")
            rows += ('<div class="row"><div class="qid">#%s · %s · %s</div>'
                     '<div class="stem">%s</div>'
                     '<div class="ans"><b>答案</b>　%s</div></div>'
                     % (qid, tag, r["qtype"], fix(app.render_q(r["stem"], r["resource_id"])), ans))
        rows += '<h3>二、双空格清理后（只压缩空格，不动文字）</h3>'
        for qid in TWO_SPACE:
            r = c.execute("select stem,resource_id from questions where id=?", (qid,)).fetchone()
            if not r:
                continue
            rows += ('<div class="row"><div class="qid">#%s</div><div class="stem">%s</div></div>'
                     % (qid, fix(app.render_q(r["stem"], r["resource_id"]))))
    html = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:22px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222}
h2{margin:0 0 6px;font-size:18px;color:#1a56c4}
h3{margin:18px 0 8px;font-size:14px;color:#5a6472;font-weight:600}
.row{background:#fff;border-radius:8px;padding:10px 14px;margin-bottom:10px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.qid{font-size:12px;color:#8a94a6;margin-bottom:5px}
.stem{line-height:1.95}
.ans{margin-top:8px;padding:8px 10px;background:#f6fbf7;border-left:3px solid #5fb377;border-radius:4px;line-height:1.85;color:#1c5230}
img.q-img{vertical-align:middle;max-width:100%%}
</style><h2>题库三类遗留 · 清除结果抽检</h2>%s""" % rows
    p = r"E:\jin\netclass\data\export\_ans_fix.html"
    open(p, "w", encoding="utf-8").write(html)
    return p


async def shot(p):
    from playwright.async_api import async_playwright
    out = r"E:\jin\netclass\data\export\三类清除_抽检.png"
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 880, "height": 1100}, device_scale_factor=2)
        await pg.goto("file:///" + p.replace("\\", "/"))
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=out, full_page=True)
        await b.close()
    return out


if __name__ == "__main__":
    print(asyncio.run(shot(build())))
