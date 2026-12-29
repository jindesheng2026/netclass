# -*- coding: utf-8 -*-
"""化学全量解析验收长图：上下标归位 / 跨卷配对补答案 / 配图 / 高中卷"""
import sys, sqlite3, re, asyncio, html as _h
sys.path.insert(0, r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"

C = sqlite3.connect(r"E:\jin\netclass\data\app.db"); C.row_factory = sqlite3.Row
SUB = re.compile("[₀-₉₊₋₌₍₎]")
# 动态选一条含 Unicode 下标的初中题
sub_q = C.execute("""select id from questions where resource_id in
   (select id from resources where subject='化学') and has_answer=1
   and (stem glob '*[₀-₉]*') and length(stem) between 40 and 160 limit 1""").fetchone()
SUB_ID = sub_q["id"] if sub_q else None

GROUPS = [
    ("一、化学式下标归位（平面数字 → Unicode 真下标）", [1584556, 1584560]),
    ("二、跨卷配对补答案（原卷版 + 同名解析版）", [1583719, 1583720]),
    ("三、配图题（图片地址重写 / 宽度适配）", [543060]),
    ("四、高中化学（.doc 解析版，化学式与离子）", [95247, 95252]),
]


def fix(h):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', h)


def build():
    parts = []
    with app.app.test_request_context("/"):
        for title, ids in GROUPS:
            ids = [i for i in ids if i]
            if not ids:
                continue
            parts.append('<h3>%s</h3>' % _h.escape(title))
            for qid in ids:
                r = C.execute("select stem,options,answer,analysis,qtype,resource_id from questions where id=?", (qid,)).fetchone()
                if not r:
                    continue
                ans = _h.escape((r["answer"] or "").strip()).replace("\n", "<br>") or "—"
                body = r["stem"] or ""
                raw = (r["options"] or "").strip()
                if raw not in ("", "[]"):
                    try:
                        import json as _j
                        opts = _j.loads(raw)
                        body += "\n" + "\n".join("%s．%s" % ("ABCDEFG"[i], t) for i, t in enumerate(opts))
                    except Exception:
                        body += "\n" + raw
                parts.append('<div class="row"><div class="qid">#%s · 卷#%s · %s</div>'
                             '<div class="stem">%s</div>'
                             '<div class="ans"><b>答案</b>　%s</div></div>'
                             % (qid, r["resource_id"], r["qtype"], fix(app.render_q(body, r["resource_id"])), ans))
    html = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:22px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222}
h2{margin:0 0 4px;font-size:18px;color:#1a56c4}
.sub{font-size:12px;color:#8a94a6;margin-bottom:10px}
h3{margin:18px 0 8px;font-size:14px;color:#5a6472;font-weight:600}
.row{background:#fff;border-radius:8px;padding:10px 14px;margin-bottom:10px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.qid{font-size:12px;color:#8a94a6;margin-bottom:5px}
.stem{line-height:1.95}
.ans{margin-top:8px;padding:8px 10px;background:#f6fbf7;border-left:3px solid #5fb377;border-radius:4px;line-height:1.85;color:#1c5230}
img.q-img{vertical-align:middle;max-width:100%%}
</style><h2>化学全量解析 · 入库验收抽检</h2>
<div class="sub">2,720 卷 / 51,431 题；化学全库 60,834 题、有答案 29,116（47.9%%）、可挑 50,650（83.3%%）</div>%s""" % "".join(parts)
    p = r"E:\jin\netclass\data\export\_chem_full.html"
    open(p, "w", encoding="utf-8").write(html)
    return p


async def shot(p):
    from playwright.async_api import async_playwright
    out = r"E:\jin\netclass\data\export\化学全量_抽检.png"
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 880, "height": 1100}, device_scale_factor=2)
        await pg.goto("file:///" + p.replace("\\", "/"))
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=out, full_page=True)
        await b.close()
    return out


if __name__ == "__main__":
    print("下标样例题:", SUB_ID)
    print(asyncio.run(shot(build())))
