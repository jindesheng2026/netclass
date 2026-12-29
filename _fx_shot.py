# -*- coding: utf-8 -*-
u"""FX 重建前后对照图"""
import sys, sqlite3, re, json, asyncio
sys.path.insert(0, r'E:\jin\netclass')
import app
app.app.config['SERVER_NAME'] = '127.0.0.1:8000'


def fix(h):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', h)


c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
PAIRS = [(14690, 1), (14731, 1), (14731, 2)]
html = ''
with app.app.test_request_context('/'):
    for rid, seq in PAIRS:
        at = c.execute('SELECT MIN(at) FROM _fx_bak_20261212 WHERE rid=?', (rid,)).fetchone()[0]
        old = c.execute("SELECT payload FROM _fx_bak_20261212 WHERE rid=? AND at=? AND json_extract(payload,'$.seq')=?", (rid, at, seq)).fetchone()
        new = c.execute('SELECT stem,options,answer FROM questions WHERE resource_id=? AND seq=?', (rid, seq)).fetchone()
        if not old or not new:
            continue
        o = json.loads(old['payload'])
        html += u'<div class="head">卷 %d · 第 %s 题</div>' % (rid, seq)
        html += u'<div class="row"><div class="tag bad">重建前</div><div class="body">%s</div></div>' % fix(app.render_q(o['stem'], rid))
        html += u'<div class="row"><div class="tag good">重建后</div><div class="body">%s' % fix(app.render_q(new['stem'], rid))
        if new['options']:
            try:
                for i, x in enumerate(json.loads(new['options'])):
                    html += u'<div class="opt">%s．%s</div>' % ('ABCDE'[i], fix(app.render_q(x, rid)))
            except Exception:
                pass
        html += u'<div class="ans">答案 %s</div></div></div>' % (new['answer'] or u'—')

doc = u"""<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:18px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222}
h2{margin:0 0 3px;font-size:18px;color:#1a56c4}.sub{color:#8a94a6;font-size:12px;margin-bottom:12px}
.head{background:#eef3fb;border-left:4px solid #1a56c4;border-radius:5px;padding:5px 11px;margin:14px 0 7px;font-size:13px;color:#1a56c4}
.row{border-radius:7px;padding:8px 12px;margin-bottom:8px;line-height:1.95;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.bad{background:#fff7f7;border-left:3px solid #e8847a}
.good{background:#f6fbf7;border-left:3px solid #5fb377}
.tag{display:inline-block;font-size:11px;color:#fff;border-radius:3px;padding:0 5px;margin-bottom:4px}
.bad .tag{background:#e8847a}.good .tag{background:#5fb377}
.opt{margin-left:12px;color:#33415c}.ans{margin-top:5px;font-size:13px;color:#2a7a4b}
img.q-img{vertical-align:middle;max-width:100%%}
</style><h2>公式/图归位修复 · 同题前后对照</h2>
<div class="sub">左红=旧解析（符号和公式图被甩到题干末尾）；右绿=按坐标重建（图回到行内原位）</div>%s""" % html
p = r'E:\jin\netclass\data\export\_fx_cmp.html'
open(p, 'w', encoding='utf-8').write(doc)


async def shot(hp, out):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={'width': 860, 'height': 900}, device_scale_factor=1)
        await pg.goto('file:///' + hp.replace('\\', '/'))
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=out, full_page=True)
        await b.close()
    return out

print(asyncio.run(shot(p, r'E:\jin\netclass\data\export\FX_归位对照_20261212.png')))
