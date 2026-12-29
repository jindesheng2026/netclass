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
<h1>D459 答案竖排分式错位残缺 + 根号丢失（#1942530）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　回源 PDF 重建；15 条同类分式错位入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：答案残缺成 0.0441/⏎10000（分子 441 丢失）；题干解析根号丢失</div>
<div class="oldbox">
<div class="tag">旧题干（√ 丢失）</div>
<div class="line badtxt">…若 x = 0.21，44100 =210，则 x 的值为．<br>x … 0.0001 0.01 1 100 10000<br>x … 0.01 0.1 1 10 100</div>
<div class="tag" style="margin-top:14px">旧答案（分式错位）</div>
<div class="line badtxt">0.0441/⏎10000</div>
<div class="tag" style="margin-top:14px">旧解析（√ 丢失）</div>
<div class="line badtxt">…且 x = 0.21，44100 =210，∴44100 左移 6 位得 x，x=0.0441．</div>
</div></div>
<div class="col"><div class="cap good">修后：答案定 0.0441，补回 √x / √44100，表头更正 √x</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">…若 √x = 0.21，√44100 = 210，则 x 的值为．<br>x … 0.0001 0.01 1 100 10000<br>√x … 0.01 0.1 1 10 100</div>
<div class="tag g" style="margin-top:14px">新答案</div>
<div class="line">0.0441（=441/10000）</div>
<div class="tag g" style="margin-top:14px">新解析</div>
<div class="line">…且 √x = 0.21，√44100 = 210，∴44100 左移 6 位得 x，x=0.0441．</div>
</div></div>
</div>
<div class="note">
<b>形态：</b>PDF 竖排分式（分子 441 / 分数线 / 分母 10000）拆行后分子未与分母归并，反与等值小数 0.0441 错位拼成 <code>0.0441/⏎10000</code>；根号 √ 属符号字体私用区，文本层丢失。<br>
<b>回源核对（源 PDF page 11，源第13题）：</b>答案竖排分式 441/10000，等值 0.0441；详解结论同为 0.0441。验算：√44100=210，√x=0.21 ⇒ x=(0.21)²=0.0441 ✓。<br>
<b>处置（备份表 <code>_r69_bak</code>）：</b>answer 取详解结论小数 0.0441；题干/解析补回 √x、√44100，表格第二行表头更正为 √x；解析步骤保留。未动组卷标志。<br>
<b>全库硬信号（台账 <code>答案分式错位候选_20261216.csv</code>）：</b>答案字段「数值/⏎纯数字」斜杠后紧跟换行，共 15 条（fill 8 / solve 7，在池 10）。多为分母重复一次（2/7、5/2、13/3、14/3）；<code>6 10/5 5</code> 系列分子存疑，不盲还原。宽口径含斜杠+换行 8,841 条多为正常分式与除法，不纳入。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>15 条待回源核验还原；回滚 <code>_r69_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D459_答案分式错位残缺_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
