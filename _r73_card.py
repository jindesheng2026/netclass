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
<h1>D463 题干后半段（条件＋设问）整段丢失（#1282443）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　回源原卷补回完整题干；答案 14 保留；A 类 1,318 条入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：只剩开头半句，评分标准与设问丢失，悬空逗号</div>
<div class="oldbox">
<div class="tag">旧题干</div>
<div class="line badtxt">在一次智力测验中有20道选择题，</div>
<div class="tag" style="margin-top:14px">旧答案（保留，核验无误）</div>
<div class="line badtxt">14</div>
</div></div>
<div class="col"><div class="cap good">修后：补回评分条件与设问，问号收束</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">在一次智力测验中有20道选择题，评分标准为：对1题给5分，错1题扣2分，不答题不给分也不扣分，小明有两道题未答，至少答对几道题，总分才不会低于60分？</div>
<div class="tag g" style="margin-top:14px">答案（保留）</div>
<div class="line">14</div>
</div></div>
</div>
<div class="note">
<b>回源验算：</b>设答对 x 道，未答 2 道，答错 18−x 道；5x−2(18−x)≥60 ⇒ 7x≥96 ⇒ x≥13.71，x 为整数取最小 <b>14</b> ✓。解析版【答案】14、【详解】结论一致。<span class="res">qtype: solve（维持）</span><br>
<b>处置（备份 <code>_r73_bak</code>）：</b>stem 按原卷补回完整条件＋设问；answer=14 保留；analysis 维持空（原卷版入库惯例）；未动组卷标志。<br>
<b>全库扫描：</b>题干半截悬空标点总命中 <code>8,386</code>；A 理科短题干强候选 <code>1,318</code>（在池 107）。英语作文条目、语文材料小题排除；知识点概念残文归 §D462，数字裂行承 §D44，图内引导语不判残缺。A 类混杂概念残文/引导语/碎片，须回源甄别，不自动补题干。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>A 类 1,318 条待回源甄别；回滚 <code>_r73_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1100},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D463_题干后半段丢失_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
