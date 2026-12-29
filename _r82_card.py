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
<h1>D472 多项式升幂排列公式丢失 + 讲义横幅残图挂题（#2105244）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 739511 seq9 整式排列　回源解析版第7页巩固训练第3题核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：各项拍平 / 横幅残图 / 解析公式空</div>
<div class="box">
<div class="tag">题干（公式残文）</div>
<div class="badtxt">把多项式 1 3− 1 2 3−+ 3 2 按 的升幂排列为 −．−</div>
<div class="tag" style="margin-top:8px">答案（碎片）</div>
<div class="badtxt">1 + − 3 − 2 −1 2 3 3</div>
<div class="tag" style="margin-top:8px">挂图（讲义横幅）</div>
<div class="badtxt">p7_1「两个多项式相减时，忽视括号的作用」<br>p7_2「易错题型五」</div>
</div></div>
<div class="col"><div class="cap good">修后：多项式重建 / 剔横幅 / 补解析公式</div>
<div class="box">
<div class="tag g">题干（重建）</div>
<div>把多项式 −1 − x³ − (1)/(2)x²y³ + 3xy² 按 x 的升幂排列为____．</div>
<div class="tag g" style="margin-top:8px">答案</div><div>−1 + 3xy² − (1)/(2)x²y³ − x³</div>
<div class="tag g" style="margin-top:8px">images</div><div>剔两张横幅 → []（文件保留）</div>
<div class="tag g" style="margin-top:8px">升幂验算</div><div>x⁰ → x¹ → x² → x³ ✓</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">卷级连带（本轮未自动改）</div>
<div class="box">
<div class="tag gray">seq5 #2105240/#2204995</div><div>挂 p2 横幅，另一排列题残文</div>
<div class="tag gray" style="margin-top:8px">seq8 #2105243/#2204998</div><div>挂 p5/p6 图</div>
<div class="tag gray" style="margin-top:8px">残副本 #2204999</div><div>pickable=0，仍挂 p7 横幅，待整卷重切去重</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">候选</div><div>多项式排列公式残缺 8 / 在池 1</div>
<div class="tag gray" style="margin-top:8px">判据</div><div>题干含升幂/降幂但缺主元字母、残留裸数字负号碎片</div>
<div class="tag gray" style="margin-top:8px">局限</div><div>横幅标题须离线看图识别，纯文本不可判；挂图错配承 §D450/§D462/§D470</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>解析版第 7 页巩固训练第 3 题，答案 `−1 + 3xy² − (1)/(2)x²y³ − x³`；升幂 x 指数 0→1→2→3 ✓。<span class="res">只改本题 stem/answer/analysis/images</span><br>
<b>记法：</b>系数分数 <code>(1)/(2)</code> 渲染 mfrac；单字符上标 ²³ 保留；负号 −。<br>
<b>验收：</b>离线渲染分式、上标落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r82_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D472_多项式排列残缺与横幅残图_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
