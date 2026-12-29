"""用 render_q 离线渲染 4 题（含样式），Playwright 截图。"""
import sys, os, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app
from playwright.sync_api import sync_playwright
from PIL import Image

QIDS = [760, 896, 1376, 1467]
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"
c = sqlite3.connect(r"data/app.db")
html = ["<html><head><meta charset='utf-8'><base href='http://127.0.0.1:8000/'>"
        "<style>body{font:17px/1.9 -apple-system,'Microsoft YaHei';padding:24px;max-width:760px}"
        ".q-img{vertical-align:middle}.q-img.sm{max-height:1.1em}</style></head><body>"]
with app.app.test_request_context("/"):
    for qid in QIDS:
        stem, opts, rid = c.execute("select stem, options, resource_id from questions where id=?", (qid,)).fetchone()
        html.append("<p><b>#%d</b></p>" % qid)
        html.append("<div>%s</div>" % str(app.render_q(stem or "", rid)))
        if opts and opts not in ("[]", ""):
            import json
            try:
                for o in json.loads(opts)[:4]:
                    t = o.get("text") if isinstance(o, dict) else str(o)
                    html.append("<div>A. %s</div>" % str(app.render_q(t or "", rid, opt=True)))
            except Exception:
                pass
        html.append("<hr>")
html.append("</body></html>")
p = r"E:\jin\netclass\data\export\_hide_fix.html"
doc = "\n".join(html)
# 把 <img src> 换成 base64，避开 file:// 页面的跨源问题
import re, base64
def _b64(m):
    url = m.group(1)
    fp = url.replace("http://127.0.0.1:8000", "").split("?")[0]
    if fp.startswith("/media/"):
        fp = "data/media/" + fp[len("/media/"):]
    fp = os.path.join(r"E:\jin\netclass", fp.lstrip("/").replace("/", os.sep))
    try:
        data = base64.b64encode(open(fp, "rb").read()).decode()
        mime = "image/png" if fp.lower().endswith(".png") else "image/jpeg"
        return "src='data:%s;base64,%s'" % (mime, data)
    except Exception:
        return m.group(0)
doc = re.sub(r"src=\"([^\"]+)\"", _b64, doc)
open(p, "w", encoding="utf-8").write(doc)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 800, "height": 1200})
    pg.goto("file:///" + p.replace("\\", "/"), wait_until="networkidle")
    pg.wait_for_timeout(1200)
    out = r"E:\jin\netclass\data\export\_hide_fix4.png"
    pg.screenshot(path=out, full_page=True)
    b.close()
print(out)
