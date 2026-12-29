# -*- coding: utf-8 -*-
"""rid737469 整卷重解析 前后对照页 + 截图"""
import sys, re, json, html
sys.path.insert(0, r"E:\jin\netclass")
import db
from playwright.sync_api import sync_playwright

RID = 737469
OUT = r"E:\jin\netclass\data\export"

def esc(s): return html.escape((s or "").replace("\n", " "))

old = db.qall("select id,seq,stem,answer,pickable from questions where resource_id=? and pickable=0 and id<? order by id", (RID, 2259642))
new = db.qall("select id,seq,stem,answer,length(analysis) ln from questions where resource_id=? and pickable=1 order by seq", (RID,))

print("旧 pickable", len(old), "新", len(new))

def block_of(seq):
    if seq <= 4: return "题型一 平方差·判定"
    if seq <= 8: return "题型二 平方差·填空"
    if seq <= 12: return "题型三 完全平方·填空"
    if seq <= 16: return "题型四 十字相乘"
    if seq <= 20: return "题型五 提公因式"
    if seq <= 24: return "二轮 题型一 简便计算"
    if seq <= 28: return "二轮 题型二 求值"
    if seq <= 32: return "二轮 题型三 材料"
    return "拓展培优练"

rows_old = "".join(
    "<tr><td class='id'>%s</td><td class='sq'>%s</td><td>%s</td><td class='ans'>%s</td></tr>"
    % (o["id"], o["seq"], esc(o["stem"])[:74], esc(o["answer"])[:22]) for o in old)

rows_new = ""
cur = None
for n in new:
    b = block_of(n["seq"])
    if b != cur:
        rows_new += "<tr class='blk'><td colspan='4'>%s</td></tr>" % b
        cur = b
    rows_new += ("<tr><td class='id'>%s</td><td class='sq'>%s</td><td>%s</td><td class='ans'>%s</td></tr>"
                 % (n["id"], n["seq"], esc(n["stem"]).replace(" ", ""), esc(n["answer"])[:26]
                    or ("<span class='noans'>解析已存，答案留空</span>" if n["ln"] > 60 else "")))

CSS = """
body{margin:0;background:#f1f3f6;font-family:"Microsoft YaHei",sans-serif;color:#1a1a1a}
.wrap{padding:22px}
.h1{font-size:23px;font-weight:700;margin:0 0 4px}
.sub{font-size:13px;color:#666;margin-bottom:16px}
.grid{display:flex;gap:16px;align-items:flex-start}
.card{background:#fff;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.08);padding:16px;flex:1;min-width:0}
h2{font-size:16px;margin:0 0 10px;padding-bottom:8px;border-bottom:2px solid #e8eaee}
h2 .tag{font-size:12px;font-weight:400;color:#888;margin-left:8px}
table{width:100%;border-collapse:collapse;font-size:12.5px;table-layout:fixed}
th{background:#f7f8fa;color:#555;font-weight:600;padding:6px;text-align:left;font-size:12px}
td{padding:6px;border-bottom:1px solid #f0f1f4;vertical-align:top;word-break:break-all;line-height:1.45}
.id{width:62px;color:#999;font-family:Consolas,monospace;font-size:11px}
.sq{width:26px;color:#666;text-align:center}
.ans{width:126px;color:#0a7b3e;font-family:Consolas,monospace;font-size:12px}
tr.blk td{background:#eef3fb;color:#2b5fa8;font-weight:700;font-size:12.5px;padding:5px 8px;border-bottom:1px solid #dfe7f5}
.noans{color:#b03030;font-family:"Microsoft YaHei";font-size:11.5px}
.note{background:#fff8e6;border-left:4px solid #f0b400;padding:10px 12px;font-size:12.5px;line-height:1.6;margin-top:12px;border-radius:0 6px 6px 0}
.bad{color:#c0392b;font-weight:700}
"""

card1 = """
<div class="wrap">
<div class="h1">rid 737469 整卷重解析 · 旧切题 vs 新切题</div>
<div class="sub">17.2 用公式法分解因式（分层练习）　35 页　学生版 p1–9 ｜ 解析版 p10–35</div>
<div class="grid"><div class="card">
<h2>修前：18 个 seq / 25 行<span class="tag">7 组同 seq 重复，块首题被并进上一题，答案跨块串位</span></h2>
<table><tr><th>id</th><th>seq</th><th>题干</th><th>库里答案</th></tr>%s</table>
<div class="note">三大症状：<b>①</b> seq6/7/8 题干尾部吞掉下一块的「1．因式分解…」；<b>②</b> 7 组同 seq 重复（5/6/7/8/9/11/12），副本 pickable=0；<b>③</b> 答案按全局题号取，跨题型错位（如 seq7 的 x²+2x−8 挂着 y(x−4)²）。</div>
</div></div></div>
""" % rows_old

def build_new(lo, hi, title):
    rows = ""
    cur = None
    for n in new:
        if not (lo <= n["seq"] <= hi):
            continue
        b = block_of(n["seq"])
        if b != cur:
            rows += "<tr class='blk'><td colspan='4'>%s</td></tr>" % b
            cur = b
        rows += ("<tr><td class='id'>%s</td><td class='sq'>%s</td><td>%s</td><td class='ans'>%s</td></tr>"
                 % (n["id"], n["seq"], esc(n["stem"]).replace(" ", ""), esc(n["answer"])[:26]
                    or ("<span class='noans'>解析已存，答案留空</span>" if n["ln"] > 60 else "")))
    return ('<div class="wrap"><div class="h1">%s</div>'
            '<div class="card"><h2>seq %d–%d<span class="tag">按「板块 + 块内题号」配对答案</span></h2>'
            '<table><tr><th>id</th><th>seq</th><th>题干</th><th>答案</th></tr>%s</table></div></div>'
            % (title, lo, hi, rows))

card2 = build_new(1, 20, "修后：36 题（1/2）基础过关练 5 个题型")
card3 = build_new(21, 36, "修后：36 题（2/2）第二轮 3 个题型 + 拓展培优练")

DOC_HEAD = '<!doctype html><html><head><meta charset="utf-8"><style>' + CSS + '</style></head><body>'
DOC_TAIL = '</body></html>'

for i, b in enumerate([card1, card2, card3], 1):
    p = OUT + r"\_r737_card%d.html" % i
    open(p, "w", encoding="utf-8").write(DOC_HEAD + b + DOC_TAIL)

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={"width": 1180, "height": 1400}, device_scale_factor=1.5)
    for i in range(1, 4):
        pg.goto("file:///" + (OUT + r"\_r737_card%d.html" % i).replace("\\", "/"))
        pg.wait_for_timeout(400)
        f = OUT + r"\_r737_card%d.png" % i
        pg.screenshot(path=f, full_page=True)
        print("shot", f)
    br.close()

