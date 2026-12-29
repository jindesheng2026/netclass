# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
before=b64(r"E:\jin\netclass\data\export\_r60_before.png")
after=b64(r"E:\jin\netclass\data\export\_r65_after.png")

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
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}
</style></head><body>
<h1>D455 近方形小几何示意图被公式档压成指甲盖（#1277581）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　纯渲染护栏收紧，未改 DB，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：题干图 97×84 被判行内公式，上屏仅 26×22.5；解析兄弟图 106×111 却正常</div><img src="__B__"></div>
<div class="col"><div class="cap good">修后：近方小插图按原始像素 1:1 上屏 97×84，解析图保持 106×111，同类判定一致</div><img src="__A__"></div>
</div>
<div class="note">
<b>形态：</b>一次函数平行四边形选择题，题干示意图位图 <code>97×84</code>（h/w=0.866，近方形）。渲染 923 窄图公式档条件 <code>0&lt;w&lt;300 且 (h&lt;110 或 h/w&lt;0.45)</code>，被 <code>h&lt;110</code> 这条腿命中，按 <code>1.65em≈26px</code> 行内公式压小；同题解析兄弟图 <code>106×111</code> 因 h≥110 落到 931 插图档保持原尺寸——同类几何图判定不一致。源 docx 内嵌原图本身就是 97×84，无高清可替换，问题在渲染护栏不在媒体。<br>
<b>处置（纯渲染层，app.py 备份 <code>app_r64_bak.py</code>）：</b>在 923 公式档前新增「近方小插图」放行分支——位图 <code>w&lt;120、55≤h&lt;110、0.45≤h/w≤1.6</code>，且（题干带「如图/坐标系…」图提示 或 图在段尾独占）、整题图 ≤3 张、非 MathType 公式对象（同名 wmf + 卷级 flag），按插图 1:1 显示；无图提示、夹在句中的单字/符号图仍走公式档，不在放行范围。<br>
<b>全库误伤统计（快脚本，scandir 只列名、头读取仅对准引用图）：</b>近方小图候选 12,538；有图提示 5,062、独占行 3,378、提示+独占 2,145、wmf 公式对象 69；<b>真几何候选（非 wmf + 提示 + 独占）2,135</b>。抽样 24 题题干均为「如图/右图/下图」配几何、电路、钟面、三视图、商标、粒子图；目验 5 张边界最小图（41×57 三角形、43×56 粒子结构、69×78 梯形、103×55 方格涂色、78×62 商标）均为真插图，未见单字/符号公式被放大。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败，与基线一致；本题 013 上屏 26×22.5 → 97×84，014 保持 106×111；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；候选台账 <code>近方小图候选_20261216.csv</code>。<br>
<b>遗留：</b>无图提示的近方小图 10,393 条仍保守留公式档；单字/符号公式位图（无同名 wmf）靠「图提示 + 独占 + 图≤3」护栏排除，后续若报「某符号被放大」再补墨迹/段数判据。
</div></body></html>"""
html=html.replace("__B__",before).replace("__A__",after)

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D455_近方小图被压小_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
