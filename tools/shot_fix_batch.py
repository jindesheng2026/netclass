"""把本轮修好的 6 道题按修复前/后并排渲染，出对照图。"""
import sys, sqlite3, json, re, asyncio
sys.path.insert(0, r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"

PAIRS = [
    # (题号, 修复前 stem, 修复后直接读库)
    (1255850, "若分式  的值为零，则x的值为（）"),
    (1235126, "先化简，再求值：已知x＝ 【IMG:p8756_056.wmf】 ，y＝3，求多项式  的值．"),
    (1236498, "有一种冠状病毒的直径约为 【IMG:p8825_006.wmf】 ，数据  可用科学记数法表示为（）"),
    (1282923, "计算  结果得 ▲ ．"),
    (1473534, "的相反数是（）"),
    (1251753, "若  ，则下列不等式一定成立的是（）．"),
]


def fix(html):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', html)


def build():
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
    rows_html = ""
    with app.app.test_request_context("/"):
        for qid, old in PAIRS:
            r = c.execute("SELECT stem,resource_id FROM questions WHERE id=?", (qid,)).fetchone()
            rid = r["resource_id"]
            o = fix(app.render_q(old, rid))
            n = fix(app.render_q(r["stem"], rid))
            rows_html += (
                f'<div class="row"><div class="qid">#{qid}</div>'
                f'<div class="cell bad"><span class="tag">修复前</span>{o}</div>'
                f'<div class="cell good"><span class="tag">修复后</span>{n}</div></div>')
    html = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:22px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222}
h2{margin:0 0 14px;font-size:17px;color:#1a56c4}
.row{background:#fff;border-radius:8px;padding:10px 14px;margin-bottom:10px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.qid{font-size:12px;color:#8a94a6;margin-bottom:4px}
.cell{padding:6px 8px;line-height:1.9;border-radius:5px;margin:3px 0}
.bad{background:#fff7f7;border-left:3px solid #e8847a}
.good{background:#f6fbf7;border-left:3px solid #5fb377}
.tag{display:inline-block;font-size:11px;color:#fff;background:#c9ced6;border-radius:3px;padding:0 5px;margin-right:6px;vertical-align:1px}
.bad .tag{background:#e8847a}.good .tag{background:#5fb377}
img.q-img{vertical-align:middle}
</style><h2>公式图顺移修复 · 题干对照</h2>%s""" % rows_html
    p = r"E:\jin\netclass\data\export\_fix6.html"
    open(p, "w", encoding="utf-8").write(html)
    return p


async def shot(html_path):
    from playwright.async_api import async_playwright
    out = r"E:\jin\netclass\data\export\配图错配_批量修复对照.png"
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 900, "height": 1000}, device_scale_factor=2)
        await pg.goto("file:///" + html_path.replace("\\", "/"))
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path=out, full_page=True)
        await b.close()
    return out


if __name__ == "__main__":
    print(asyncio.run(shot(build())))
