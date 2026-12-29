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
<h1>D461 方程组题干缺一行 + 负指数分式答案分子丢失（#1953034）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　回源 PDF 重建；答案 3 → 1/3，补回方程组①与指数上标；486 条方程组残缺入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：方程组①丢失；答案取成分母 3；解析 3⁻¹ 错算成 1；指数掉成裸字母</div>
<div class="oldbox">
<div class="tag">旧题干（①方程丢失，只剩②残行）</div>
<div class="line badtxt">若关于 x，y 的方程组 的解满足 x+y=-2，则 9m÷3n 的值为 ．<br>x-2y=n</div>
<div class="tag" style="margin-top:14px">旧答案（分子 1 丢失）</div>
<div class="line badtxt">3</div>
<div class="tag" style="margin-top:14px">旧解析（结论错 + 上标丢失）</div>
<div class="line badtxt">…9m÷3n=(32)m÷3n=32m÷3n=32m-n=3-1=<b>1</b>，<br>故答案为： ；</div>
</div></div>
<div class="col"><div class="cap good">修后：方程组两行补回；答案 1/3；解析 3⁻¹=1/3；指数上标落地</div>
<div class="newbox">
<div class="tag g">新题干</div>
<div class="line">若关于 x，y 的方程组<br>{2x−y=2m−1<br>&nbsp;x−2y=n<br>的解满足 x+y=−2，则 9<sup>m</sup>÷3<sup>n</sup> 的值为 ．</div>
<div class="tag g" style="margin-top:14px">新答案</div>
<div class="line">1/3</div>
<div class="tag g" style="margin-top:14px">新解析</div>
<div class="line">…9<sup>m</sup>÷3<sup>n</sup>=(3²)^m÷3<sup>n</sup>=3<sup>2m</sup>÷3<sup>n</sup>=3<sup>2m−n</sup>=3<sup>−1</sup>=<b>1/3</b>，<br>故答案为：1/3．</div>
</div></div>
</div>
<div class="note">
<b>回源验算：</b>①−② 得 2m−n=x+y+1；代入 x+y=−2 得 2m−n=−1；9<sup>m</sup>÷3<sup>n</sup>=3<sup>2m−n</sup>=3<sup>−1</sup>=1/3 ✓。源解析版【答案】1/3、【详解】结论一致。<span class="res">qtype: solve（维持）</span><br>
<b>处置（备份 <code>_r71_bak</code>）：</b>题干补回方程组两行；answer 更正 1/3；解析补回①、变量指数 caret 记法，结论更正 1/3。未动组卷标志。<br>
<b>全库扫描：</b>方程组题干残缺（含「方程组」、无方程图、文本层等号 &lt;2）<code>486</code> 条（在池 319）入台账；方程在图里、一行双等式、诗文情境题已排除。负指数分式分子残缺承 §D459，指数上标丢失承 §D59，不重复单列。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变。<br>
<b>遗留：</b>486 条待回源补方程；回滚 <code>_r71_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D461_方程组残缺与分式答案分子丢失_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
