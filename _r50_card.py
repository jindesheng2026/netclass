# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
after=b64(r"E:\jin\netclass\data\export\_r46_after.png")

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
<h1>D453 答案/解析整段错配到另一道题（#1965198）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　回源回填正确答案解析，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：一次函数几何题，答案解析却是同卷另一道「道具包采购」应用题</div>
<div class="oldbox">
<div class="tag">错配的答案（旧 answer）</div>
<div class="line">(1) 道具包的单价为 60 元，道具包的单价为 65 元；</div>
<div class="line">(2) 购买道具包 75 个，道具包 25 个，总采购成本最低，最低成本是 6125 元．</div>
<div class="tag" style="margin-top:14px">错配的解析（旧 analysis 片段）</div>
<div class="line">（1）解：设道具包的单价为 x 元，则道具包的单价为 x+5 元，1200/(x+5)=2·650/x，解得 x=60……</div>
<div class="line">（2）解：设购买总成本为 y 元……y=−5x+6500……最低成本 6125 元．</div>
<div class="line" style="color:#999">—— 题干却是：直线 l₁:y₁=−x+2、l₂ 过 D(0,5) 交 l₁ 于 C(−1,m)，求交点/解析式/等面积点 P，与采购无关。</div>
</div></div>
<div class="col"><div class="cap good">修后：回源解析版 p23 回填正确答案解析，题干符号补全，配图保留</div><img src="__A__"></div>
</div>
<div class="note">
<b>形态：</b>学生版 p4 第 12 题（几何）的答案解析，被配成同卷 p10/p37 第 12 题（道具包采购应用题）的答案解析——同卷题号错位，整段 answer、analysis 张冠李戴；题干斜体字母/下标被抽取层抽残（直线、点、坐标丢失）。<br>
<b>处置（回源核对后回填，备份表 <code>_r43_bak</code>）：</b>题干按 p4 补回 l₁:y₁=−x+2、l₂:y₂=kx+b、D(0,5)、C(−1,m)、△PBC/△ABC；答案回填 C(−1,3)、y₂=2x+5、P(1/2,6)；解析按 p23 三小步重建。中点验算：C 为 AP 中点，A(−5/2,0)，P=2C−A=(1/2,6) ✓。标志位未动（卷内整体 final=0，本题保持 final=0/pickable=1）。<br>
<b>全库同类：</b>词集重合度粗扫 200,754 道有答案解答题，候选 3,035（A 几何题干/经济答案 701，B 应用题干/几何答案 2,334）。抽样绝大多数误报：物理单位 N/J/m/s、小学作图题"圆/点/图形"、答案残缺"证明见解析"被词集误伤；整段错配需实体句对齐或回源判定，<b>不批量自动处置</b>，台账留痕 <code>答案错配候选_台账_20261216.csv</code>。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败，与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；修后页面道具包残文 0，分式块 5 个堆叠正确。
</div></body></html>"""
html=html.replace("__A__",after)

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D453_答案解析错配_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
