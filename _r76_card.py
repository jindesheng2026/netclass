# -*- coding: utf-8 -*-
import sys, os, pathlib
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

import base64, mimetypes
def fu(p):
    b=base64.b64encode(open(p,"rb").read()).decode()
    return f"data:image/png;base64,{b}"
old=fu(r"E:\jin\netclass\data\export\_r76_old.png")
old2=fu(r"E:\jin\netclass\data\export\_r76_old2.png")
new=fu(r"E:\jin\netclass\data\media\512881\p512881_p2_3.png")

html=f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}}
h1{{font-size:22px;margin:0 0 6px}}
.sub{{color:#666;font-size:13px;margin-bottom:18px}}
.row{{display:flex;gap:20px}}
.col{{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}}
.cap{{padding:10px 14px;font-size:15px;font-weight:700}}
.cap.bad{{color:#c0392b}}.cap.good{{color:#279746}}
.box{{padding:14px;display:flex;gap:12px;align-items:flex-start}}
.box img{{max-width:100%;border:1px solid #ddd;border-radius:6px}}
.oldimg{{width:46%;height:auto}}
.newimg{{width:150px;height:auto}}
.tag{{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}}
.tag.g{{background:#eaf7ee;color:#279746}}
.note{{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}}
.res{{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}}
</style></head><body>
<h1>D466 题干挂跨题整页/条带截图（#1562612 / #1562636）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　越界题图回源换干净坐标系；28,327 条宽幅大图入复核台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：题图上半是相邻上一题（选项方程组 / 解析块）</div>
<div class="box">
<img class="oldimg" src="{old}">
<img class="oldimg" src="{old2}">
</div></div>
<div class="col"><div class="cap good">修后：只留本题干净坐标系（164×172）</div>
<div class="box">
<img class="newimg" src="{new}">
<div style="font-size:13px;line-height:1.9">
<div class="tag g">题干（保留）</div>
<div>直线 y＝kx+b 过 A(−1,−2)、B(−2,0)，y＝2x 过 A，求 2x＜kx+b＜0 解集</div>
<div class="tag g" style="margin-top:10px">答案（保留）</div>
<div>B．−2＜x＜−1</div>
</div>
</div></div>
</div>
<div class="note">
<b>回源核对：</b>原卷 PDF 第2页第11题，干净坐标系为内嵌图 xref 70；解析版第10页 xref 159（同图 164×172）。题干文字、选项 A.x＜−2 / B.−2＜x＜−1 / C.−2＜x＜0 / D.−1＜x＜0、答案 B、解析均无误，仅题图裁切越界。<span class="res">qtype: choice（维持）</span><br>
<b>处置（备份 <code>_r76_bak</code>）：</b>两张越界大图回源换干净坐标系，文件名不变、题干 IMG 引用不动；旧图存 <code>media/512881/_bak/</code>；stem/options/answer/analysis/组卷标志不动。<br>
<b>全库扫描：</b>题干带图、单图 ≥150KB 且图宽 ≥1100px，命中 <code>28,327</code>（在池 10,911）。口径偏宽，仅作复核候选：A 跨题条带（含相邻题选项/问句）、B 解析文字块图（【分析】【详解】截图，红字占比高可优先）；多联电路图、邮票四联、宽幅坐标系等正常宽幅图为误伤。<br>
<b>验收：</b>离线渲染两题图引用不变、坐标系干净落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>28,327 条待人工/二次像素复核；回滚 <code>_r76_bak</code> 按旧媒体路径还原 .bak。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1050},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D466_题干挂跨题截图_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
