# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db, app

QIDS = [2084357, 2147843, 2147194, 2114407, 2145091, 1648137]

def build(qid, tag):
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        r = c.execute("select q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.resource_id from questions q where q.id=?", (qid,)).fetchone()
        t = tuple(r)
    rid = t[6]
    with app.app.test_request_context("/"):
        stem = app.render_q(t[1] or "", rid)
        anl = app.render_q(t[4] or "", rid) if t[4] else ""
        opts = app.render_q(t[2] or "", rid, opt=True) if t[2] and t[2] != "[]" else ""
    return (u'<div class="card"><div class="h">%s #%s <span style="color:#888;font-size:.78em">%s</span></div>'
            u'%s%s%s%s</div>') % (tag, qid, t[0],
                                  (u'<div class="lab">题干</div><div class="txt">%s</div>' % stem),
                                  (u'<div class="lab">选项</div><div class="txt">%s</div>' % opts) if opts else "",
                                  (u'<div class="lab">答案</div><div class="txt ans">%s</div>' % (t[3] or u"（空）").replace("\n", "<br>")),
                                  (u'<div class="lab">解析</div><div class="txt">%s</div>' % anl) if anl else u'<div class="lab">解析</div><div class="txt dim">（空）</div>')

body = []
for qid in QIDS:
    body.append(build(qid, u"修复后"))
DOC = u"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{margin:0;padding:26px 32px;font:15px/1.9 "Microsoft YaHei","PingFang SC",sans-serif;color:#222;background:#fff}
.card{border:1px solid #e2e2e2;border-radius:9px;padding:15px 18px 17px;margin:0 0 18px;background:#fff}
.card.before{background:#fdf7f7;border-color:#eccfcf}
.card.after{background:#f6fbf6;border-color:#c6e5c6}
.h{font-size:13px;color:#777;margin:0 0 8px;font-weight:600}
.lab{display:inline-block;font-size:11px;color:#999;border-left:3px solid #ccc;padding-left:6px;margin:14px 0 3px}
.txt{white-space:pre-wrap;line-height:2}
.ans{color:#b3261e;font-weight:600}
.dim{color:#999}
img{max-width:100%;height:auto;vertical-align:middle;margin:2px 0}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
.tbl{border-collapse:collapse}
.tbl td,.tbl th{border:1px solid #ccc;padding:3px 8px}
</style></head><body>__BODY__</body></html>"""
p = r"E:\jin\netclass\data\export\_q6e3_preview.html"
open(p, "w", encoding="utf-8").write(DOC.replace("__BODY__", "\n".join(body)))
print("页 →", p)
