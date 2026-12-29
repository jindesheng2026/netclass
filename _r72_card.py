# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px;margin-bottom:18px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
.oldbox,.newbox{padding:18px 20px;font-size:13px;line-height:1.9}
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}
.tag.g{background:#eaf7ee;color:#279746}
.line{margin-bottom:6px}
.badtxt{color:#c0392b}
.note{margin-top:6px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
.qt{font-weight:700;font-size:14px;margin:6px 0 10px}
</style></head><body>
<h1>D462 讲义标题 + 方法总结/解题技巧段落混入题干尾部（#1271974、#1272093）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　剥离下一小节讲义段与书签图标，题图、答案保留；1,119 条入台账，库量不变</div>

<div class="qt">#1271974　rid25037 变式4-4 等腰三角形（solve）</div>
<div class="row">
<div class="col"><div class="cap bad">修前：题干末尾挂「类型五」标题 + 方法总结/解题技巧 + 书签图标</div>
<div class="oldbox">
<div class="tag">旧题干（题面 + 三角形题图后接讲义段）</div>
<div class="line badtxt">（24-25 八年级上·江苏盐城·期中）在△ABC 中，点 D 在边 BC 上，若直线将△ABC 分割成一个直角三角形和一个等腰三角形，则∠…的度数是　．<br>【三角形 ABC 题图】<br>📘 <b>类型五、等腰三角形中与新定义型问题…</b><br>方法总结 1.新定义转化…2.按关系分类…<br>解题技巧 1.举例验证…2.检验双条件…</div>
</div></div>
<div class="col"><div class="cap good">修后：仅留题面 + 三角形题图，讲义段与图标剥离</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">（24-25 八年级上·江苏盐城·期中）在△ABC 中，点 D 在边 BC 上，若直线将△ABC 分割成一个直角三角形和一个等腰三角形，则∠…的度数是　．<br>【三角形 ABC 题图】</div>
<div class="tag g" style="margin-top:14px">答案（保留，三情形答案图）</div>
<div class="line">答案图 或 答案图 或 答案图</div>
</div></div>
</div>

<div class="qt">#1272093　rid25045 变式2-2 一元一次不等式（solve）</div>
<div class="row">
<div class="col"><div class="cap bad">修前：题干末尾挂「类型三」标题 + 方法总结/解题技巧 + 书签图标</div>
<div class="oldbox">
<div class="tag">旧题干（题面 + 数轴图后接讲义段）</div>
<div class="line badtxt">已知如图是关于 x 的不等式的解集，则 a 的值为　．<br>【数轴解集图】<br>📘 <b>类型三、利用一元一次不等式的整数解求参数…</b><br>方法总结 1.先解含参不等式…2.数轴定界…<br>解题技巧 1.画数轴定位…2.端点单独验…</div>
</div></div>
<div class="col"><div class="cap good">修后：仅留题面 + 数轴图，讲义段与图标剥离</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">已知如图是关于 x 的不等式的解集，则 a 的值为　．<br>【数轴解集图】</div>
<div class="tag g" style="margin-top:14px">答案（保留）</div>
<div class="line">1</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>两题分别对应学生版 docx【变式4-4】【变式2-2】；「类型五/类型三」属下一小节开头，方法总结/解题技巧在文本框内被 parser 带入上一题。两张书签图标 MD5 一致（同款装饰），题图（三角形、数轴）保留。<span class="res">qtype: solve（维持）</span><br>
<b>处置（备份 <code>_r72_bak</code>）：</b>从「类型N、」标题行起整段删除，同步剔除装饰图标；answer/analysis/题型/组卷标志不动。<br>
<b>全库扫描：</b>讲义段落混入题干定稿 <code>1,119</code> 条（在池 91；总命中 1,151，首行卷标题误伤 32）。数学 1,003 / 物理 103 / 化学 6 / 英语 4 / 语文 2 / 历史 1；solve 1,104 / fill 10 / choice 5。语文英语材料串行归 §D456，整题沦为讲义步骤段另案。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>1,119 条待回源剥离；书签图标留待版式专项。回滚 <code>_r72_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1700},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D462_讲义段落混入题干_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
