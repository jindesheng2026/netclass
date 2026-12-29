# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
.oldbox,.newbox{padding:18px 20px;font-size:13px;line-height:1.9}
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}
.tag.g{background:#eaf7ee;color:#279746}
.line{margin-bottom:6px}
.badtxt{color:#c0392b}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
</style></head><body>
<h1>D457 负指数分数底数被 cmap 抽成竖排乱码 + 题干答案残缺（#2109015）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　本题回源 PDF 重建；53 条同类 cmap 竖排乱码入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：第(1)问分数底数丢失；答案(1) 残缺成 ²；解析底数抽成乱码串</div>
<div class="oldbox">
<div class="tag">旧题干</div>
<div class="line badtxt">计算下列各题：(1)-2<br>（1）(-1)2019+(2) -(3.14-π)⁰<br>（2）2018×2020-20192<br>（3）(x+2)(x-2)-(x-2)²<br>（4）(a-b)²(a+b)²</div>
<div class="tag" style="margin-top:14px">旧答案（残缺）</div>
<div class="line badtxt">（1）²；（2）-1；（3）4x -8；（4）a4 - 2a2b² +b4</div>
<div class="tag" style="margin-top:14px">旧解析（底数乱码）</div>
<div class="line badtxt">（1）(-1)2019 + 骣 ç çç桫 1 … ÷÷÷ -2 -(3.14-p)⁰ = (-1)+4-1 = 2</div>
</div></div>
<div class="col"><div class="cap good">修后：回源 PDF page 11 重建，qtype 改 solve，上标与括号分式补回</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">计算下列各题：<br>（1）(-1)²⁰¹⁹ + (1/2)⁻² − (3.14−π)⁰<br>（2）2018×2020 − 2019²<br>（3）(x+2)(x−2) − (x−2)²<br>（4）(a−b)²(a+b)²</div>
<div class="tag g" style="margin-top:14px">新答案</div>
<div class="line">（1）2；（2）-1；（3）4x−8；（4）a⁴−2a²b²+b⁴．</div>
<div class="tag g" style="margin-top:14px">新解析(1)</div>
<div class="line">(-1)²⁰¹⁹ + (1/2)⁻² − (3.14−π)⁰ = (-1) + 4 − 1 = 2</div>
</div></div>
</div>
<div class="note">
<b>形态：</b>PDF 内 MathType 公式竖排分式、矩阵大括号的私用区字形无 cmap 映射，分子分母与括号被拆成 骣/ç/桫/÷÷÷ 合成字符；负指数、上标随竖排错位脱落。本题第(1)问底数 1/2、负指数 −2 丢失，答案(1) 只剩 ²。<br>
<b>处置（回源 PDF 重建，备份表 <code>_r67_bak</code>）：</b>按源卷 page 11 题号对齐，四小问干净式回填，分数底数写括号分式 <code>(1/2)</code>，上标补 Unicode；qtype 由 fill 改 solve。验算：(1) -1+4-1=2 ✓；(2) 2019²−1−2019²=-1 ✓；(3) 4x−8 ✓；(4) a⁴−2a²b²+b⁴ ✓。离线渲染三字段无乱码残留，<code>&lt;sup&gt;</code> 上标结构正常。<br>
<b>全库硬信号（台账 <code>cmap分式乱码候选_20261216.csv</code>）：</b>含 <code>骣</code>/<code>÷÷÷</code> 共 53 条（在池 32 / 已出池 21）——分式竖排 37、不等式组残文 7、选项残文 4、根式括号分式 3、矩阵大括号 2。剔除误伤：13 条「桫椤」植物名；<code>ç</code> 2,350 条过宽不纳入。本批文本层无坐标，不可靠批量复原，能回源干净重建的才单题回填，其余留台账。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；只改本题 stem/answer/analysis/qtype，未动组卷标志。<br>
<b>遗留：</b>台账 53 条待回源核验重建；<code>ç</code> 宽口径残留待结合上下文判定。回滚 <code>_r67_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D457_负指数分数底数cmap乱码_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
