# -*- coding: utf-8 -*-
import sys, sqlite3, re, asyncio, json
sys.path.insert(0, r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"]="127.0.0.1:8000"

GROUPS=[[1924192,1839234,2112066,1876826,2259555],[2259493,2259571,2147359,1869262,1838921]]
FIELDS=["stem","answer","analysis"]
def fix(h): return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', h or "")

def bak(c,qid):
    d={}
    for f in FIELDS:
        r=c.execute("select old from _r93_bak where id=? and field=?",(qid,f)).fetchone()
        if r: d[f]=r["old"]
    return d
def new(c,qid):
    r=c.execute("select * from questions where id=?",(qid,)).fetchone(); rid=r["resource_id"]; o={}
    for f in FIELDS: o[f]=fix(app.render_q(r[f] or "",rid))
    opts=json.loads(r["options"] or "[]")
    if opts: o["options"]="　".join("%s.%s"%(chr(65+i),fix(app.render_q(x,rid))) for i,x in enumerate(opts))
    return o

def block(d,tag,cls):
    p=[]
    if d.get("stem"): p.append('<div class="k">题干</div><div>%s</div>'%d["stem"])
    if d.get("options"): p.append('<div class="k">选项</div><div>%s</div>'%d["options"])
    if d.get("answer"): p.append('<div class="k">答案</div><div>%s</div>'%d["answer"])
    if d.get("analysis"): p.append('<div class="k">解析</div><div>%s</div>'%d["analysis"])
    return '<div class="cell %s"><span class="tag">%s</span>%s</div>'%(cls,tag,"".join(p))

CSS="""<style>
body{margin:0;padding:18px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:14px;color:#222;max-width:1000px}
h2{margin:0 0 12px;font-size:16px;color:#1a56c4}
.row{background:#fff;border-radius:8px;padding:10px 14px;margin-bottom:10px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.qid{font-size:12px;color:#8a94a6;margin-bottom:4px;font-weight:bold}
.cell{padding:6px 10px;line-height:1.85;border-radius:5px;margin:4px 0}
.bad{background:#fff7f7;border-left:3px solid #e8847a}
.good{background:#f6fbf7;border-left:3px solid #5fb377}
.k{font-size:12px;color:#8a94a6;margin-top:4px}
.tag{display:inline-block;font-size:11px;color:#fff;background:#c9ced6;border-radius:3px;padding:0 5px;margin-right:6px}
.bad .tag{background:#e8847a}.good .tag{background:#5fb377}
img.q-img{vertical-align:middle}</style>"""

def build(c,ids,title):
    rows=""
    with app.app.test_request_context("/"):
        for qid in ids:
            rows+=('<div class="row"><div class="qid">#%d</div>'+block(bak(c,qid),"修复前","bad")+block(new(c,qid),"修复后","good")+"</div>")%qid
    p=r"E:\jin\netclass\data\export\_r93_compare_%d.html"%(GROUPS.index(ids)+1)
    open(p,"w",encoding="utf-8").write("<!doctype html><meta charset='utf-8'>"+CSS+"<h2>%s</h2>"%title+rows)
    return p

async def shot(p,out):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        pg=await b.new_page(viewport={"width":1040,"height":900},device_scale_factor=1)
        await pg.goto("file:///"+p.replace("\\","/")); await pg.wait_for_timeout(800)
        await pg.screenshot(path=out,full_page=True); await b.close()

async def main():
    c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
    for i,g in enumerate(GROUPS):
        p=build(c,g,"D483 修复前后对照（%d/2）"%(i+1))
        out=r"E:\jin\netclass\data\export\_r93_修复对照_%d_20261216.png"%(i+1)
        await shot(p,out); print(out)

if __name__=="__main__": asyncio.run(main())
