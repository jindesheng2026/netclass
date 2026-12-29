# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px;margin-bottom:16px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}.cap.gray{color:#777}
.box{padding:14px 18px;font-size:13px;line-height:1.9}
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:6px}
.tag.g{background:#eaf7ee;color:#279746}
.tag.gray{background:#f0f0f0;color:#555}
.badtxt{color:#c0392b}
.note{background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
</style></head><body>
<h1>D478 分式不等式材料题分式/不等式组拍平散落 + 题尾混入板块标题（#2127097）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 739554 seq9 分式不等式阅读理解　回源 .pdf 第15/54–55页核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：分式堆叠散落、分数残片、板块标题混入</div>
<div class="box">
<div class="tag">stem</div><div class="badtxt">(x-2)/(x+1)、(2x+3)/(x-1)、(x²+1)/(x-3) 分子分母两行散落；末尾混入「巩固训练」</div>
<div class="tag">answer</div><div class="badtxt">1/2、2/3 拍平成 `- &lt; x &lt;` 残片</div>
<div class="tag">analysis</div><div class="badtxt">不等式组两行打散，情况②③分数散落；末带入「1．阅读理解：」</div>
</div></div>
<div class="col"><div class="cap good">修后：三段重建、分式归位、残文剔除</div>
<div class="box">
<div class="tag g">stem</div><div>材料符号法则 + 三小问；分式 (分子)/(分母) 归一，无「巩固训练」标题</div>
<div class="tag g">answer</div><div>(1) {a&gt;0,b&lt;0} 或 {a&lt;0,b&gt;0}；(2) x&gt;2 或 x&lt;−1；(3) x&gt;3 或 −(1)/(2)&lt;x&lt;(2)/(3)</div>
<div class="tag g">analysis</div><div>【分析】→【详解】三情况分类讨论；不等式组两行归位，无下题编号残文</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">三问验算</div>
<div class="box">
<div class="tag gray">(1)</div><div>a/b&lt;0 分子分母异号 → 一正一负两组</div>
<div class="tag gray" style="margin-top:6px">(2)</div><div>同号得正 → x&gt;2 或 x&lt;−1</div>
<div class="tag gray" style="margin-top:6px">(3)</div><div>x²+1 恒正约去；两正 x&gt;3；两负 −(1)/(2)&lt;x&lt;(2)/(3)；第三组无解 ✓</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">收紧</div><div>末行独占板块标题 1,462 / 在池 148</div>
<div class="tag gray" style="margin-top:6px">宽口径</div><div>题尾 24 字内含标题 2,227 / 在池 280</div>
<div class="tag gray" style="margin-top:6px">误伤</div><div>正文「举一反三，应用创新」标签、语文/历史引导语；分式散落无可靠自动判据，须回源逐题重建</div>
</div></div>
</div>

<div class="note">
<b>卷级连带：</b>rid 739554 #2127090–#2127095、#2127098、#2127099、#2127101 不等式组/方程组大括号与公式散落，登记待整卷回源重建。<span class="res">只改本题 stem/answer/analysis</span><br>
<b>记法：</b>分式 (分子)/(分母)（mfrac）；单字母材料句沿用 a/b；不等式组 {条件，条件} 逗号并列；x² 上标保留；负号 −。<br>
<b>验收：</b>离线渲染分式/简分数 mfrac、上标落地，无错表、无残文；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r88_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1280},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D478_分式不等式材料题拍平_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
