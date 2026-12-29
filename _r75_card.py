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
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
</style></head><body>
<h1>D465 参考数据根式 √ 丢失 + 答案首空上标误存（#1292774）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　参考段补 √(3)/√(10)/√(19)，答案首空 ³→3；233 条入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：参考数据裸数字；答案首空存成上标 ³</div>
<div class="oldbox">
<div class="tag">旧参考数据段</div>
<div class="line badtxt">参考数据 3 ≈1.73，10 ≈ 3.16，19 ≈ 4.36</div>
<div class="tag" style="margin-top:14px">旧答案（首空上标 ³）</div>
<div class="line badtxt">（1）³；10；9</div>
</div></div>
<div class="col"><div class="cap good">修后：根式上划线落地；答案 3；10；9 干净</div>
<div class="newbox">
<div class="tag g">新参考数据段</div>
<div class="line">参考数据 <b>√(3)</b>≈1.73，<b>√(10)</b>≈3.16，<b>√(19)</b>≈4.36</div>
<div class="tag g" style="margin-top:14px">新答案</div>
<div class="line">（1）3；10；9<br>（2）消防车两次救援移动的距离约为3.6m</div>
</div></div>
</div>
<div class="note">
<b>回源核对：</b>原卷 PDF 第18题云梯救援：A 处竖直差 9−3=6m，水平 √(10²−6²)=8m；B 处竖直差 12−3=9m，水平 √(19)≈4.36m；AB=8−√19≈3.6m。解析版【答案】（1）3；10；9，（2）3.6m ✓。DM=3（车高）、BB′=10（梯长）、A′M=9（救人高度）。<span class="res">qtype: fill（维持）</span><br>
<b>处置（备份 <code>_r75_bak</code>）：</b>stem 参考数据补根号 <code>√(n)</code>（mathify 渲染 mrad 根号上划线）；answer 首空 ³ 改普通 3；analysis/qtype/组卷标志不动。<br>
<b>全库扫描：</b>stem 含「参考数据」与「≈」、整段无 √/sqrt，段内裸数字 ≈ 小数，命中 <code>233</code>（在池 111），全部数学。三角函数值、π 取值混在同段需回源甄别；角度数字带 ° 已排除；根号在公式图里的不判文本丢失。<br>
<b>验收：</b>离线渲染三根式上划线落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；修复后本题已不命中判据。<br>
<b>遗留：</b>233 条待回源补根号、甄别角度/π 误伤；回滚 <code>_r75_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1050},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D465_参考数据根式丢失_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
