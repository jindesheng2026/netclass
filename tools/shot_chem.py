"""化学试点卷渲染截图：题干 + 选项 + 答案，Playwright 出图。"""
import sys, os, sqlite3, json, re, base64
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app
from playwright.sync_api import sync_playwright

# (resource_id, [seq...])
PICK = [(727732, [4, 14, 24]), (727733, [4, 11, 15]), (727735, [3, 10]), (727737, [5, 12])]
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"
c = sqlite3.connect(r"data/app.db")
html = ["<html><head><meta charset='utf-8'><base href='http://127.0.0.1:8000/'>"
        "<style>body{font:16px/1.85 -apple-system,'Microsoft YaHei';padding:20px;max-width:720px;color:#222}"
        "h4{margin:18px 0 4px;color:#0a58ca}.ans{color:#0a7d33;background:#f2fbf4;padding:6px 8px;border-radius:4px;font-size:14px}"
        ".q-img{vertical-align:middle}.q-img.sm{max-height:1.1em}</style></head><body>"]
with app.app.test_request_context("/"):
    for rid, seqs in PICK:
        rn = c.execute("select name from resources where id=?", (rid,)).fetchone()[0]
        html.append("<h3>#%d %s</h3>" % (rid, rn[:40]))
        for seq in seqs:
            row = c.execute("select id,stem,options,answer,qtype,images from questions where resource_id=? and seq=?",
                            (rid, seq)).fetchone()
            if not row:
                continue
            qid, stem, opts, ans, qtype, imgs = row
            html.append("<h4>第 %d 题（%s）</h4>" % (seq, qtype))
            html.append("<div>%s</div>" % str(app.render_q(stem or "", rid)))
            if opts and opts not in ("[]", ""):
                try:
                    for i, o in enumerate(json.loads(opts)[:5]):
                        t = o.get("text") if isinstance(o, dict) else str(o)
                        html.append("<div>%s. %s</div>" % ("ABCD"[i], str(app.render_q(t or "", rid, opt=True))))
                except Exception:
                    pass
            html.append("<div class='ans'>答：%s</div>" % str(app.render_q(ans or "（无答案）", rid)))
html.append("</body></html>")
p = r"E:\jin\netclass\data\export\_chem_trial.html"
doc = "\n".join(html)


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
    pg = b.new_page(viewport={"width": 780, "height": 1400})
    pg.goto("file:///" + p.replace("\\", "/"), wait_until="networkidle")
    pg.wait_for_timeout(1500)
    out = r"E:\jin\netclass\data\export\_chem_trial.png"
    pg.screenshot(path=out, full_page=True)
    b.close()
print(out)
