# -*- coding: utf-8 -*-
"""生成 §166 前后对照 HTML"""
import sys, os, json
sys.path.insert(0, r"E:\jin\netclass")
import db
import app as A

OUT = r"E:\jin\netclass\data\export"
CARDS = [
    (2143492, "4 图堆题干 → 按 x 重排进 A/B/C/D（答案 B 对上升直线）"),
    (2256721, "同卷 4 图反序 → 重排"),
    (2130062, "4 图反序重排进 A/B/C/D（答案 A 对第一图）"),
]

CSS = """
<style>
body{font:15px/1.75 -apple-system,"Microsoft YaHei",sans-serif;margin:0;background:#eef1f5}
.wrap{padding:18px}
.head{background:#1f2d3d;color:#fff;padding:12px 18px;font-size:17px;font-weight:600}
.card{background:#fff;margin:14px 0;border-radius:8px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.12)}
.ttl{background:#f7f9fc;padding:10px 16px;font-weight:600;border-bottom:1px solid #e3e8ef}
.cols{display:flex}
.col{flex:1;padding:14px 16px;min-width:0}
.col.b{border-right:1px dashed #dde3ea;background:#fffaf7}
.tag{display:inline-block;font-size:12px;padding:1px 7px;border-radius:3px;margin-bottom:8px}
.tag.before{background:#ffe6dd;color:#b8441c}
.tag.after{background:#e3f6e8;color:#1f7a3f}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
sup{font-size:.72em;vertical-align:.55em;line-height:0}
.stem{word-break:break-word}
.opt{font-weight:600;margin:2px 0 4px}
.optv{margin-left:1.2em}
.ans{margin-top:10px;color:#1f7a3f;font-weight:600}
.imgrow{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0}
.imgrow img{border:1px solid #dde3ea;border-radius:4px;max-height:150px}
.old{color:#b8441c;font-family:monospace;font-size:12px;word-break:break-all}
</style>
"""


def fx(h):
    return (h or "").replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')


def card(qid, note):
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        b = c.execute("select stem, options, answer from _q44_bak where id=?", (qid,)).fetchone()
        a = c.execute("select stem, options, answer, resource_id, images from questions where id=?", (qid,)).fetchone()
    rid = a[3]
    with A.app.test_request_context("/"):
        bs = A.render_q(b[0] or "", rid) if b else ""
        as_ = A.render_q(a[0] or "", rid)
        bo = ""
        ao = ""
        try:
            bo_l = json.loads(b[1] or "[]")
        except Exception:
            bo_l = []
        try:
            ao_l = json.loads(a[1] or "[]")
        except Exception:
            ao_l = []
        bo = "".join("<div>%s</div>" % A.render_q(o, rid, opt=True) for o in bo_l) or "<span class='old'>（空）</span>"
        ao = "".join("<div><b>%s．</b> %s</div>" % ("ABCD"[i], A.render_q(o, rid, opt=True)) for i, o in enumerate(ao_l))
    return """
<div class="card">
  <div class="ttl">#%d &nbsp;<span style="font-weight:400;color:#667">%s</span></div>
  <div class="cols">
    <div class="col b"><span class="tag before">修复前</span>
      <div class="stem">%s</div>
      <div class="old">options: %s</div>
    </div>
    <div class="col"><span class="tag after">修复后</span>
      <div class="stem">%s</div>
      <div class="opts" style="margin-top:10px">%s</div>
      <div class="ans">答案不变：%s</div>
    </div>
  </div>
</div>""" % (qid, note, bs, (b[1] if b else ""), as_, ao, (a[2] or ""))


body = "".join(card(q, n) for q, n in CARDS)
html = """<!DOCTYPE html><html><head><meta charset="utf-8">%s</head><body>
<div class="head">§166 选项图堆题干 · 按原卷 x 坐标重排（25 题）</div>
<div class="wrap">%s</div></body></html>""" % (CSS, body)
p = os.path.join(OUT, "_q44_preview.html")
open(p, "w", encoding="utf-8").write(fx(html))
print("预览:", p)
