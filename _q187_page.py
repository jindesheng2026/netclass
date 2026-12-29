# -*- coding: utf-8 -*-
"""§165 前后对照页：#1872964 / #1702549 / #1703155"""
import sys, os, json
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db
import app as A

OUT = r"E:\jin\netclass\data\export"

CSS = """
body{font-family:"Microsoft YaHei",sans-serif;background:#eef1f5;margin:0;padding:18px;font-size:15px;color:#1f2328}
.card{background:#fff;border-radius:8px;padding:14px 18px;margin-bottom:14px;box-shadow:0 1px 3px rgba(0,0,0,.10)}
.card h3{margin:0 0 8px;font-size:15px;color:#0b57d0;border-left:4px solid #0b57d0;padding-left:8px}
.row{display:flex;gap:14px}
.col{flex:1;min-width:0;border:1px solid #e3e6ea;border-radius:6px;padding:10px 12px}
.col.bad{background:#fff6f6;border-color:#f2c6c6}
.col.good{background:#f5fbf6;border-color:#bfe3c8}
.tag{display:inline-block;font-size:12px;padding:1px 7px;border-radius:9px;margin-bottom:6px;font-weight:700}
.tag.bad{background:#fde2e2;color:#a11}
.tag.good{background:#dcf5e2;color:#17692c}
.box{background:#fafbfc;border:1px dashed #ccd2d9;border-radius:5px;padding:8px 10px;font-size:14px;line-height:1.75;max-height:300px;overflow:auto}
.meta{font-size:12px;color:#667;margin-top:6px}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
sup{font-size:.72em;vertical-align:.55em;line-height:0}
img{max-width:100%}
"""


def card(qid, before, after, note="", out=False):
    def render(d):
        with A.app.test_request_context('/'):
            opts = d.get("options_list") or []
            h = A.render_q(d["stem"], d["resource_id"], opt=False)
            parts = [str(h)]
            if opts:
                parts.append('<div style="margin-top:6px">')
                for o in opts:
                    parts.append('<div>· %s</div>' % str(A.render_q(o, d["resource_id"], opt=True)))
                parts.append("</div>")
            parts.append('<div class="meta">answer: %s</div>' % str(A.render_q(d.get("answer") or "", d["resource_id"])))
            parts.append('<div class="meta">analysis:</div><div class="box">%s</div>' % str(A.render_q(d.get("analysis") or "", d["resource_id"])))
        return "".join(parts)

    right = ('<div style="padding:10px 4px;font-size:15px;color:#17692c;line-height:2.0">'
             '<b>已出池</b>　pickable = 0<br>'
             '<div class="meta">原因：题干本身是讲义的知识点段落（「按角分类」+「要点诠释」+ 三角形分类树图），'
             '不是一道题；answer/analysis 是另一道作图题（画中线、画高、求面积 4）的内容，属答案串题。<br>'
             '该卷 32 页，p1–p4 全是知识点，p5 起才是「巩固训练」真题——整卷切题失败，'
             '只切进 5 条知识点碎片，真题一道没入库。5 条全部出池。</div></div>'
             ) if out else '<div class="box">%s</div>' % render(after)

    return """
<div class="card"><h3>#%s %s</h3>
<div class="row">
 <div class="col bad"><span class="tag bad">修复前</span><div class="box">%s</div></div>
 <div class="col good"><span class="tag good">修复后</span>%s</div>
</div></div>
""" % (qid, note, render(before), right)


def fetch(tbl, qid):
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        r = c.execute("select id, resource_id, stem, options, answer, analysis, pickable from %s where id=?" % tbl, (qid,)).fetchone()
    if not r: return None
    d = dict(r)
    try:
        d["options_list"] = json.loads(d.get("options") or "[]")
    except Exception:
        d["options_list"] = []
    return d


SPEC = [
    (1872964, "_q187_out_bak", "questions", "题干=讲义「按角分类/要点诠释」段落，整卷 5 题同病 → 出池", True),
    (1702549, "_q187_bak", "questions", "stem 前半是「加权平均数」知识点段落，真题干 703 被压到后面 → 剥前缀", False),
    (1703155, "_q187_bak", "questions", "answer 是「π−2」（715 蒙古包题串入）→ 剥前缀 + 答案/解析按原卷重建", False),
]

body = []
for item in SPEC:
    qid, btbl, atbl, note = item[:4]
    out = item[4] if len(item) > 4 else False
    b = fetch(btbl, qid)
    a = fetch(atbl, qid)
    if not b or not a:
        print("!! 缺", qid); continue
    body.append(card(qid, b, a, note, out))

DOC = """<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>""" % (CSS, "".join(body))
p = os.path.join(OUT, "_q187_preview.html")
open(p, "w", encoding="utf-8").write(DOC)
print("→", p, len(DOC))
