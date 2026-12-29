# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
before=b64(r"E:\jin\netclass\data\export\_r33_before.png")
after=b64(r"E:\jin\netclass\data\export\_r38_after_ana.png")

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
img{width:100%;display:block}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
</style></head><body>
<h1>D452 拍平分式被拆成三行：上下堆叠分数未还原（#1953306）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　单题文本重建，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：分子一行、等号一行、分母一行，读不出 650/(2x-3)=400/x</div><img src="__B__"></div>
<div class="col"><div class="cap good">修后：两式线性化为 (A)/(B)，页面堆叠成分式，解析段同步还原</div><img src="__A__"></div>
</div>
<div class="note">
<b>形态：</b>PDF 上下堆叠的分式被 pdfplumber 抽成「分子行 / 含等号中行 / 分母行」三行，如 <code>650 400</code> / <code>= </code> / <code>2x-3 x</code>，无括号、无分数线坐标，mathify 只认 <code>(A)/(B)</code>，无法自动归位。<br>
<b>处置（单题人工重建，回源核对）：</b>解法一 <code>650/(2x-3)=400/x</code>，解法二 <code>650/x=2·(400/x)-3</code>；题干、解析两字段四处分式线性化写回，末尾「页」残行清除；备份表 <code>_r33_bak</code>。代数链复核：解法一 150x=1200→x=8，解法二 3x=150→x=50，与答案（甲13、乙8；(1)②③）一致。<br>
<b>全库同类：</b>窄判据扫描 5,488 题 / 9,580 块，分 A 数字分数 2,631、B 含变量 4,928、C 几何比例/符号噪音 2,021。抽查即使 A 桶纯数字，仍混着独立数字、线段比例、年份、±= 碎片——文本层丢了坐标，分子分母配对不可靠，<b>不批量自动还原</b>，台账留痕 <code>拍平分式三行_台账_20261216.csv</code>。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败，与基线一致；库量、pickable、opts_bad 不变；本题标志位 pickable=1/final=1/opts_bad=0/有答案。
</div></body></html>"""
html=html.replace("__B__",before).replace("__A__",after)

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D452_拍平分式三行_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
