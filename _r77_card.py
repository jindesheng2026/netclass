# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(p):
    return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
wrong=b64(r"E:\jin\netclass\data\media\27562\p27562_p3_1.png")

html=f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}}
h1{{font-size:22px;margin:0 0 6px}}
.sub{{color:#666;font-size:13px;margin-bottom:18px}}
.row{{display:flex;gap:20px;margin-bottom:16px}}
.col{{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}}
.cap{{padding:10px 14px;font-size:15px;font-weight:700}}
.cap.bad{{color:#c0392b}}.cap.good{{color:#279746}}
.box{{padding:14px 18px;font-size:13px;line-height:1.9}}
.tag{{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:6px}}
.tag.g{{background:#eaf7ee;color:#279746}}
.badtxt{{color:#c0392b}}
.wrongimg{{width:120px;border:1px solid #ddd;border-radius:6px;margin-top:6px}}
.note{{background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}}
.res{{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}}
</style></head><body>
<h1>D467 解析残缺 / 根式丢失 / 答案副本 / 配图错位（#1956824、#1291840）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　两题回源修复；解析缺段 5,121、答案副本 396 入台账，库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">例一 #1956824 修前：根式丢失、答案四片副本、末尾讲义标题</div>
<div class="box">
<div class="tag">旧题干</div>
<div class="badtxt">5 -2 的相反数是 ；5 -2 的绝对值是 ．</div>
<div class="tag" style="margin-top:8px">旧答案（双份等价写法）</div>
<div class="badtxt">2- 5 /- 5 + 2 5 -2 /-2+ 5</div>
<div class="tag" style="margin-top:8px">旧解析末尾</div>
<div class="badtxt">…故答案为：2- 5 ， 5 -2 ．<br>题型二 实数的分类</div>
</div></div>
<div class="col"><div class="cap good">例一修后：根式落地、主答案、去讲义标题</div>
<div class="box">
<div class="tag g">新题干</div>
<div>√(5)-2 的相反数是 ；√(5)-2 的绝对值是 ．</div>
<div class="tag g" style="margin-top:8px">新答案</div>
<div>2-√(5)；√(5)-2</div>
<div class="tag g" style="margin-top:8px">新解析</div>
<div>解：√(5)-2 的相反数是 2-√(5)；绝对值是 √(5)-2．</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap bad">例二 #1291840 修前：解析只剩点评；挂第18题分式图</div>
<div class="box">
<div class="tag">旧解析（缺分析/解答）</div>
<div class="badtxt">【点评】本题主要考查了多项式的因式分解……是解题的关键．</div>
<div class="tag" style="margin-top:8px">错配图（相邻第18题分式）</div>
<img class="wrongimg" src="{wrong}">
</div></div>
<div class="col"><div class="cap good">例二修后：三段齐全；剔错配图</div>
<div class="box">
<div class="tag g">新解析</div>
<div>【分析】先提出公因式，再利用十字相乘法进行因式分解．<br>【解答】8a³﹣6a²﹣2a＝2a（4a²﹣3a﹣1）＝2a（a﹣1）（4a+1）．<br>【点评】……</div>
<div class="tag g" style="margin-top:8px">答案（保留，验算无误）</div>
<div>2a（a﹣1）（4a+1）．　images=[]</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>例一解析版第8页第5题，√5−2>0，相反数 2−√5、绝对值 √5−2；例二解析版第18页第17题，2a(a−1)(4a+1) 展开=8a³−6a²−2a ✓。<span class="res">两题 qtype 维持 solve</span><br>
<b>处置（备份 <code>_r77_bak</code>）：</b>例一补根式、答案取主写法、删讲义标题；例二补分析/解答段、剔错配图（图文件保留供第18题复用）。stem/answer/analysis/images 定点改，组卷标志不动。<br>
<b>全库扫描：</b>A 解析缺分析解答段 <code>5,121</code>（在池 3,473，抽样全真）；B 答案等价副本 <code>396</code>（在池 335，裸分数系数/单位双写/多小问分隔为误伤，须回源甄别）。<br>
<b>验收：</b>离线渲染根式上划线、指数 ³² 落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>A 待回源补段；B 待甄别；回滚 <code>_r77_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1200},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D467_解析残缺与配图错位_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
