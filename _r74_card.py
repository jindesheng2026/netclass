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
.opt{margin-left:10px}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
</style></head><body>
<h1>D464 选项尾部混入页眉/章节标题残文（#1945589）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　D 项剥离章节名、解析去孤字「页」；答案 C 保留；4,041 条入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：D 项挂「页 12.9 逆命题…」页眉；解析末行多孤字「页」</div>
<div class="oldbox">
<div class="tag">旧选项</div>
<div class="line opt">A．0　B．1　C．2</div>
<div class="line opt badtxt">D．3 页 12.9 逆命题、逆定理</div>
<div class="tag" style="margin-top:14px">旧解析末行</div>
<div class="line badtxt">故选：C．<br>页</div>
</div></div>
<div class="col"><div class="cap good">修后：D 项＝3；解析末行干净</div>
<div class="newbox">
<div class="tag g">新选项</div>
<div class="line opt">A．0　B．1　C．2　D．3</div>
<div class="tag g" style="margin-top:14px">新解析末行</div>
<div class="line">故选：C．</div>
<div class="tag g" style="margin-top:14px">答案（保留）</div>
<div class="line">C</div>
</div></div>
</div>
<div class="note">
<b>回源核对：</b>解析版 PDF 第30题选项 A．0 / B．1 / C．2 / D．3 干净，【答案】C，详解「综上，存在逆定理的是①③，一共 2 个，故选：C．」。页眉章节名与页码被 parser 带到 D 项及解析末行。<span class="res">qtype: choice（维持）</span><br>
<b>处置（备份 <code>_r74_bak</code>）：</b>D 项按「页」切分保留选项值 3；analysis 剔除末行孤字「页」；answer/stem/组卷标志不动。<br>
<b>全库扫描：</b>选项含分层练习/一课一练/学生版/教师版/资料库/公众号/页码/.pdf/课时/股份有限公司等硬信号，命中 <code>4,041</code>（在池 3,260）。数学 1,712 / 物理 2,045 / 化学 89 等。正文出现「微信/公众号/书页」为误伤；选项串入他项残文承 §D449，水印整段承 D458。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>4,041 条待回源剥离；回滚 <code>_r74_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1050},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D464_选项混入页眉残文_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
