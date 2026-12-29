# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
after=b64(r"E:\jin\netclass\data\export\_r53_after.png")

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
img{width:100%;display:block}
.oldbox{padding:18px 20px;font-size:13.5px;line-height:1.9}
.oldbox .tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}
.oldbox .line{margin-bottom:6px}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
</style></head><body>
<h1>D454 答案拍平重复两遍 + 下一题残文混入题干/解析末尾（#1948807）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　单题回源重建 + A 类 168 条答案批量去重，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：答案重复拍平，末尾挂下一题分段函数大括号残行</div>
<div class="oldbox">
<div class="tag">错答案（旧 answer，源 PDF 答案行与详解末尾答案行各抓一次）</div>
<div class="line">-2或 2/2 或-2</div>
<div class="tag" style="margin-top:14px">混入的下一题残文（旧 stem / analysis 末尾）</div>
<div class="line">{ a - b(0 ≤ a &lt; b)</div>
<div class="line" style="color:#999">—— 残行属下一题第 26 题定义运算“*”的分段函数，本题（同伴方程新定义）题干与解析本不应出现。</div>
</div></div>
<div class="col"><div class="cap good">修后：回源 p2/p13 重建，答案 −2 或 2，残行清除，下标上标补回</div><img src="__A__"></div>
</div>
<div class="note">
<b>形态：</b>① 答案被同一份答案抓两次，按 <code>/</code> 拼成 <code>A或B/B或A</code> 重复串；② 下一题的分段函数大括号残行（<code>{ a-b(0≤a&lt;b)</code>）挂在本题 stem / analysis 末尾；③ 斜体上标平方 <code>ax2</code>、根下标 x₁/x₂ 抽残。<br>
<b>处置（单题回源重建，备份表 <code>_r51_bak</code>）：</b>题干按学生版 p2 补回 x²/ax² 与定义；答案取详解末尾干净表述 <code>−2 或 2</code>；解析按 p13 三小步重建、补 x₁=−2、x₂=2，清除末尾 26 题残行。验算：方程一根 {2,−2}，另一根 {−3,n}，恰一个公共根 ⇒ n=2 或 −2 ✓。<br>
<b>全库同类批量处置（A 类，备份表 <code>_r52_bak</code>）：</b>双解答案 <code>A或B/B或A</code> 两段 token 集合完全相同、段内含“或”、中文占比低，判据规整、不新增不猜测，<b>168 条自动去重保留第一段</b>；1 条残题（#2093931 答案 <code>/ 或 / 或</code> 无数字）排除留人工。<br>
<b>B 类留痕不处置：</b>字段末尾 <code>{</code> 起头的孤行大括号 165 条，抽样多为本组卷自身不等式组/分段函数残缺，与“下题残文”分不开，台账 <code>答案重复与残文_台账_20261216.csv</code>；待回源或坐标级判定。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败，与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；只改 answer/stem/analysis 文本，未动组卷标志。
</div></body></html>"""
html=html.replace("__A__",after)

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D454_答案重复与残文_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
