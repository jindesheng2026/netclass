# -*- coding: utf-8 -*-
"""D483 本轮修复前后对照图：old 取自 _r93_bak，new 读库离线渲染。"""
import sys, sqlite3, re, asyncio
sys.path.insert(0, r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"]="127.0.0.1:8000"

IDS=[1924192,1839234,2112066,1876826,2259555,2259493,2259571,2147359,1869262,1838921]
FIELDS=["stem","answer","analysis"]

def fix(html):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', html or "")

def bak_old(c,qid):
    d={}
    for f in FIELDS:
        r=c.execute("select old from _r93_bak where id=? and field=?",(qid,f)).fetchone()
        if r: d[f]=r["old"]
    return d

def render(c,qid):
    r=c.execute("select * from questions where id=?",(qid,)).fetchone()
    rid=r["resource_id"]; out={}
    for f in FIELDS:
        out[f]=fix(app.render_q(r[f] or "", rid))
    opts=__import__("json").loads(r["options"] or "[]")
    if opts:
        out["options"]="　".join("%s.%s"%(chr(65+i), fix(app.render_q(o,rid))) for i,o in enumerate(opts))
    return out

def build():
    c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
    rows=""
    with app.app.test_request_context("/"):
        for qid in IDS:
            old=bak_old(c,qid); new=render(c,qid)
            def block(d,tag,cls):
                parts=[]
                if d.get("stem"): parts.append('<div class="k">题干</div><div>%s</div>'%d["stem"])
                if d.get("options"): parts.append('<div class="k">选项</div><div>%s</div>'%d["options"])
                if d.get("answer"): parts.append('<div class="k">答案</div><div>%s</div>'%d["answer"])
                if d.get("analysis"): parts.append('<div class="k">解析</div><div>%s</div>'%d["analysis"])
                return '<div class="cell %s"><span class="tag">%s</span>%s</div>'%(cls,tag,"".join(parts))
            rows+=('<div class="row"><div class="qid">#%d</div>'
                   +block(old,"修复前","bad")+block(new,"修复后","good")+"</div>")
    html="""<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:22px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222;max-width:1080px}
h2{margin:0 0 14px;font-size:17px;color:#1a56c4}
.row{background:#fff;border-radius:8px;padding:10px 14px;margin-bottom:10px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.qid{font-size:12px;color:#8a94a6;margin-bottom:4px;font-weight:bold}
.cell{padding:6px 10px;line-height:1.9;border-radius:5px;margin:4px 0}
.bad{background:#fff7f7;border-left:3px solid #e8847a}
.good{background:#f6fbf7;border-left:3px solid #5fb377}
.k{font-size:12px;color:#8a94a6;margin-top:4px}
.tag{display:inline-block;font-size:11px;color:#fff;background:#c9ced6;border-radius:3px;padding:0 5px;margin-right:6px;vertical-align:1px}
.bad .tag{background:#e8847a}.good .tag{background:#5fb377}
img.q-img{vertical-align:middle}
</style><h2>D483 解析错误题修复前后对照（%d 题）</h2>%s"""%(len(IDS),rows)
    p=r"E:\jin\netclass\data\export\_r93_compare.html"
    open(p,"w",encoding="utf-8").write(html)
    return p

async def shot(html_path):
    from playwright.async_api import async_playwright
    out=r"E:\jin\netclass\data\export\_r93_修复对照_20261216.png"
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        pg=await b.new_page(viewport={"width":1120,"height":1000},device_scale_factor=2)
        await pg.goto("file:///"+html_path.replace("\\","/"))
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path=out,full_page=True)
        await b.close()
    return out

if __name__=="__main__":
    print(asyncio.run(shot(build())))
