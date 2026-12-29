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
<h1>D468 填空误标 solve 校正 + 同卷残副本登记（#1956824 / #2199910；复核 #1291840）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　一题题型回源校正；池外残副本登记；#1291840 复核通过，库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">#1956824 修前：填空题误标 solve</div>
<div class="box">
<div class="tag">旧题型</div><div>qtype = solve</div>
<div class="tag" style="margin-top:8px">题干（两空）</div>
<div>√(5)-2 的相反数是 ；√(5)-2 的绝对值是 ．</div>
<div class="tag" style="margin-top:8px">答案（两空）</div><div>2-√(5)；√(5)-2</div>
</div></div>
<div class="col"><div class="cap good">#1956824 修后：回源版面归 fill</div>
<div class="box">
<div class="tag g">新题型</div><div>qtype = fill</div>
<div class="tag g" style="margin-top:8px">回源依据</div>
<div>学生版第1页第5题，两处下划线空，答案单值成对</div>
<div class="tag g" style="margin-top:8px">保留</div><div>stem / answer / analysis 不动</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">#2199910 同卷池外残副本（不进组卷）</div>
<div class="box">
<div class="tag gray">现状</div>
<div>has_answer=0　pickable=0　txt_bad=题干尾部并入下一题</div>
<div class="tag gray" style="margin-top:8px">残题干</div>
<div class="badtxt">5 -2的相反数是 ；5 -2 的绝对值是 ．<br>1．下列说法正确的是（）A…D…</div>
<div class="tag gray" style="margin-top:8px">处置</div><div>不删题、不重解析；待整卷重切时与正本去重</div>
</div></div>
<div class="col"><div class="cap good">#1291840 复核通过：无新缺陷</div>
<div class="box">
<div class="tag g">解析三段齐全</div>
<div>【分析】提公因式+十字相乘；【解答】2a(4a²−3a−1)=2a(a−1)(4a+1)；【点评】…</div>
<div class="tag g" style="margin-top:8px">验算</div><div>2a(a−1)(4a+1)=8a³−6a²−2a ✓　solve 判定正确</div>
<div class="tag g" style="margin-top:8px">处置</div><div>未再改动；错配图已于 D467 剔除</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>#1956824 源卷为填空（两横线），题型以版面为准（承 §D460）；#1291840 源卷为解答题，solve 无误。<span class="res">仅改 #1956824 一题 qtype</span><br>
<b>双份口径：</b>学生版/解析版各切一遍，同题双份是既有结构；池外残副本不进组卷。残题干被下一题污染后无法文本配对，按 rid+序号邻近或答案反查，留待整卷重切去重，本轮不沉淀宽口径重复台账。<br>
<b>验收：</b>离线渲染根式上划线落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>回滚：</b><code>_r78_bak</code> 记录 qtype old/new，按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1100},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D468_题型校正与残副本_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
