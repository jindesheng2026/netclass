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
<h1>D460 题型回源复核 + 解析末行标题残文 / 上标丢失（#1949183）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　回源 PDF 复核；题型维持 solve，剥离末行小节标题、补回数字上标；5,705 条末行标题残文 + 17,229 条 solve 疑似填空入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：上标掉成裸数字；解析尾挂下一小节标题残文</div>
<div class="oldbox">
<div class="tag">旧题干（108 / 103 上标丢失，折行拆开）</div>
<div class="line badtxt">光在真空中的传播速度约为 3×108 米/秒，太阳光照射到某星球需要 2×103秒，求该星球与太阳<br>的距离（结果用科学记数法表示）</div>
<div class="tag" style="margin-top:14px">旧答案（1011 上标丢失）</div>
<div class="line badtxt">6×1011米</div>
<div class="tag" style="margin-top:14px">旧解析（末行残文 + 上标丢失）</div>
<div class="line badtxt">解：由题意得，3×108 ×2×103 = 6×1011（米），<br>答：该星球与太阳的距离 6×1011米．<br><span style="background:#fdecea">题型三、用科学记数法表示绝对值小于 1 的数</span></div>
</div></div>
<div class="col"><div class="cap good">修后：上标补回，末行标题剥离；题型回源复核维持 solve</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">光在真空中的传播速度约为 3×10⁸ 米/秒，太阳光照射到某星球需要 2×10³ 秒，求该星球与太阳的距离（结果用科学记数法表示）</div>
<div class="tag g" style="margin-top:14px">新答案</div>
<div class="line">6×10¹¹米（渲染 6×10<sup>11</sup>米）</div>
<div class="tag g" style="margin-top:14px">新解析</div>
<div class="line">解：由题意得，3×10⁸ ×2×10³ = 6×10¹¹（米），<br>答：该星球与太阳的距离 6×10¹¹米．<br><span style="color:#279746">（末行「题型三、…」残文已剥离）</span></div>
</div></div>
</div>
<div class="note">
<b>题型判定：</b>回源版面（源 PDF page 2）第10题无 A–D 选项括号、无填空下划线（对比19/20题有下划线）、无作答留白，是一步列式求距离应用题，解析有解有答 → <code>solve</code> 成立，不改题型；验算 3×10⁸×2×10³=6×10¹¹ ✓。<span class="res">qtype: solve（维持）</span><br>
<b>处置（备份 <code>_r70_bak</code>）：</b>剥离 analysis 末行小节标题；题干/答案/解析补回 10⁸、10³、10¹¹；题干折行合并。未动组卷标志。<br>
<b>全库扫描：</b>①解析末行裸小节标题残文 <code>5,705</code>（在池 3,792；solve 2,431 / choice 989 / fill 372）入台账；②solve 槽位疑似填空 <code>17,229</code>（在池 7,864）宽口径混杂选择丢选项/语文主观题，不自动改，逐题回源；本卷 7 道真填空 + 1 道选择丢选项单列子台账。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>台账待回源逐条处置；回滚 <code>_r70_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D460_题型复核与解析末行标题残文_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
