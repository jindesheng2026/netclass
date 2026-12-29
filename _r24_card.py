# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()

before = b64(r"E:\jin\netclass\data\export\_r03_before.png")
after = b64(r"E:\jin\netclass\data\export\_r12_after.png")

html = """<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px;color:#1a1a1a}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
img{width:100%;display:block}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;color:#333;line-height:1.8}
.note b{color:#1a1a1a}
</style></head><body>
<h1>D451 题干待填表被拆错：表头掉出表外、数据行少列（#1252759）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　纯渲染层修复，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：表头行漏到表外残留管道符，普通款/升级款只剩 3 列、普通款被当成表头</div><img src="__BEFORE__"></div>
<div class="col"><div class="cap good">修后：待填表正确排成 3 行 4 列，表头 / 普通款 / 升级款对齐</div><img src="__AFTER__"></div>
</div>
<div class="note">
<b>根因：</b>待填表数据行以 <code>|</code> 结尾，旧代码 <code>strip('|')</code> 把尾部空列剥掉，数据行比表头少一列；列数自洽不通过时整块不转、却只跳过首行，表头行留在表外，剩余数据行下一轮自成 2 行 3 列错表。<br>
<b>修复（app.py _tableize）：</b>split 保留首尾空段；列不齐时按最大列数补齐（头空表左补、其余右补）；列差 &gt;1 的双行合并表头表整块保留文本；判定失败整块跳过，不再只跳首行让余行自成错表。<br>
<b>全库回归：</b>表块 22,954；旧转新不转仅 <b>39</b>（均为双行合并表头表，保守保留竖线文本）；旧不转新转 <b>2,790</b>（真实待填表 / 统计表被正确排成表）。golden 300 条：通过 281 / 失败 19，与基线一致，无新增回归。<br>
<b>边界：</b>曾尝试整块公式特征护栏（根号 / △ / ≤≥ / 分式 / 紧贴竖线），抽查发现这些符号在物理实验表（△h、△L）、统计区间表、几何图形表里同样高频，误伤真实表，已整体回退；代数式误拆仍由 is_row 竖线空白判据负责。
</div>
</body></html>"""
html = html.replace("__BEFORE__", before).replace("__AFTER__", after)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1228, "height": 1400}, device_scale_factor=2)
    pg.set_content(html, wait_until="load")
    pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D451_题干表格错位_2026-12-16.png", full_page=True)
    b.close()
print("card saved")
