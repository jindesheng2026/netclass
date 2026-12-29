# -*- coding: utf-8 -*-
"""统一质检总览卡"""
import sys, os, json, html
sys.path.insert(0, r"E:\jin\netclass")
import qc_rules

OUT = r"E:\jin\netclass\data\export"
full = json.load(open(os.path.join(OUT, "qc_scan_full.json"), encoding="utf-8"))
ver = json.load(open(os.path.join(OUT, "qc_scan_verify.json"), encoding="utf-8"))

GROUP_NAME = {"A": "A 组 · 文本卫生", "B": "B 组 · 结构", "C": "C 组 · 媒体", "D": "D 组 · 语义"}
rows = []
last = None
for code, name, group, sev, kind, fn, src in qc_rules.RULES:
    if group != last:
        rows.append("<tr class='g'><td colspan='6'>%s</td></tr>" % GROUP_NAME[group])
        last = group
    f = full["stat"].get(code, 0)
    n = ver["stat"].get(code, 0)
    cls = "hit" if f else "zero"
    rows.append(
        "<tr><td class='c'>%s</td><td>%s</td><td class='k'>%s</td><td class='n %s'>%s</td>"
        "<td class='n %s'>%s</td><td class='s'>%s</td></tr>"
        % (code, name, kind, cls, f or "–", "ok" if n == 0 else "bad", n or "0", src))

CSS = """
body{margin:0;background:#eef1f5;font-family:"Microsoft YaHei",sans-serif;color:#1a1a1a}
.wrap{padding:22px}
.h1{font-size:24px;font-weight:700;margin:0 0 6px}
.sub{font-size:13px;color:#666;margin-bottom:14px}
.kpis{display:flex;gap:12px;margin-bottom:14px}
.kpi{flex:1;background:#fff;border-radius:10px;padding:14px 16px;box-shadow:0 2px 8px rgba(0,0,0,.07)}
.kpi .v{font-size:26px;font-weight:700;color:#1a4f8a;line-height:1.1}
.kpi .l{font-size:12px;color:#777;margin-top:4px}
.kpi.hi .v{color:#c0392b}
.kpi.good .v{color:#0a7b3e}
.card{background:#fff;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.08);padding:14px 16px}
table{width:100%;border-collapse:collapse;font-size:12.5px;table-layout:fixed}
th{background:#f7f8fa;color:#555;font-weight:600;padding:6px;text-align:left;font-size:12px}
td{padding:5px 6px;border-bottom:1px solid #f1f2f5;word-break:break-all}
tr.g td{background:#eef3fb;color:#2b5fa8;font-weight:700;font-size:12.5px}
.c{width:58px;font-family:Consolas,monospace;color:#888}
.k{width:52px;color:#555}
.n{width:64px;text-align:right;font-family:Consolas,monospace}
.n.hit{color:#c0392b;font-weight:700}
.n.zero{color:#bbb}
.n.ok{color:#0a7b3e;font-weight:700}
.s{width:150px;color:#999;font-size:11.5px}
.note{background:#f0f7f0;border-left:4px solid #27ae60;padding:10px 12px;font-size:12.5px;line-height:1.75;margin-top:12px;border-radius:0 6px 6px 0}
"""

card = """
<div class="wrap">
<div class="h1">全库统一质检 · 34 条判据一次跑完</div>
<div class="sub">口径：pickable=1 全部题目；判据合并自 §1–§167 的 60+ 族历史问题，去掉了已验证高误报的宽判据</div>
<div class="kpis">
  <div class="kpi"><div class="v">706,794</div><div class="l">复核时池内题量（首扫 710,014）</div></div>
  <div class="kpi hi"><div class="v">4,680</div><div class="l">首扫命中（3 条规则）</div></div>
  <div class="kpi"><div class="v">3,220</div><div class="l">出池处置（S05 1,401 / S06 1,352 / M02 468）</div></div>
  <div class="kpi good"><div class="v">0</div><div class="l">复核命中（34 条规则全清零）</div></div>
</div>
<div class="card">
<table>
<tr><th>规则</th><th>名称</th><th>处置</th><th>首扫</th><th>复核</th><th>来源</th></tr>
%s
</table>
<div class="note"><b>31 条规则首扫即 0 命中</b>：页脚、卷名残尾、公众号水印、栏目名尾、题干泄答案、题干吞下一题、解析吞下一题、答案混题干、答案粘章节、字体塌陷、IMG 断头、反斜杠、cedilla、字面下标、科学记数法、分式拍平、选项前缀、空选项、题干空/过短、只剩图标记、选择题无选项、qtype 非法、题干混解题过程、配图缺失、选项图堆题干、如图无图、称有表无表 —— 历史族已清干净，<b>不是靠本轮新修</b>。<br>
<b>3 条有命中并已处置</b>：同卷题干完全重复（2,860 行 → 每组留 1 条，出池副本 1,401）、同卷长答案塌缩（1,352 行 → 全部出池，需回原卷重解析）、配图破图 ≤8px（468 行 → 出池，图本身损坏无法修）。<br>
<b>已剔除的高误报判据</b>：像素「图太大／太小」双轴、`见试题解答内容` 类占位语、`（1）错误` 判断题壳、16×16 图标、短题干字数阈值。</div>
</div>
</div>
""" % "\n".join(rows)

DOC = ('<!doctype html><html><head><meta charset="utf-8"><style>' + CSS +
       '</style></head><body>' + card + '</body></html>')
p_html = os.path.join(OUT, "_qc_card.html")
open(p_html, "w", encoding="utf-8").write(DOC)

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={"width": 1120, "height": 900}, device_scale_factor=1.6)
    pg.goto("file:///" + p_html.replace("\\", "/"))
    pg.wait_for_timeout(400)
    p_png = os.path.join(OUT, "统一质检_全库总览_20261214.png")
    pg.screenshot(path=p_png, full_page=True)
    br.close()
print("shot", p_png)

