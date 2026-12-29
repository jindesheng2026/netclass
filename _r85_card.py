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
<h1>D475 填空答案填进空里 + 答案占位符未回填（#2110349 / #2108356）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　两题均 fill　回源解析版/学生版第2、3、9页核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：答案嵌空 / 系数丢失 / 段序乱</div>
<div class="box">
<div class="tag">#2110349</div>
<div class="badtxt">多项式 xy −πx² +3 的次数是__二__</div>
<div class="badtxt">系数 (1/2) 丢失；analysis【点评】前置、夹试卷标题</div>
<div class="tag" style="margin-top:8px">#2108356</div>
<div class="badtxt">气温是 3 ℃．（空线消失）</div>
<div class="badtxt">answer＝「见试题解答内容」占位符；analysis 缺【分析】、残括号）</div>
</div></div>
<div class="col"><div class="cap good">修后：空线恢复 / 答案归位 / 三段重排</div>
<div class="box">
<div class="tag g">#2110349</div>
<div>多项式 (1)/(2)xy −πx² +3 的次数是____．</div>
<div>answer＝二；analysis【分析】→【解答】→【点评】</div>
<div class="tag g" style="margin-top:8px">#2108356</div>
<div>气温是____℃．</div>
<div>answer＝3；analysis 补【分析】、剔残括号，三段重排</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">验算</div>
<div class="box">
<div class="tag gray">#2110349</div><div>xy、πx² 均二次；π 是常数 → 二次三项式，次数 二 ✓</div>
<div class="tag gray" style="margin-top:8px">#2108356</div><div>−2+9−4＝−6+9＝3 ✓</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">候选</div><div>收紧 6,168 / 在池 76；宽口径 22,946 / 在池 379</div>
<div class="tag gray" style="margin-top:8px">判据</div><div>`__短答案__` 包裹、inner ≤15 无标点/IMG</div>
<div class="tag gray" style="margin-top:8px">误伤</div><div>比较符、待算式、单位词、跨空中间文字；B 类空线消失须回源，不批量挖空</div>
</div></div>
</div>

<div class="note">
<b>卷级连带：</b>rid 742003 残副本 #2222623 / #2222624，正本 #2108357（答案「﹣4」嵌题干、占位符）登记待整卷重切去重（承 §D468）。<span class="res">只改本题 stem/answer/analysis</span><br>
<b>记法：</b>系数分数 (1)/(2)；负号 −；上标 ² 保留；解答句「北方某地」照源卷。<br>
<b>验收：</b>离线渲染分式/上标落地、空线恢复无残留；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r85_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D475_填空答案填进空里_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
