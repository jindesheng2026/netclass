# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px;margin-bottom:16px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}.cap.gray{color:#777}
.box{padding:14px 18px;font-size:13px;line-height:1.9}
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:6px}
.tag.g{background:#eaf7ee;color:#279746}
.tag.gray{background:#f0f0f0;color:#555}
.badtxt{color:#c0392b}
.note{background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
</style></head><body>
<h1>D473 阅读题过程段错位到解析末尾 + 段序混乱（#1846805）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 731558 seq43 分组分解阅读题　回源解析版第35页末第53题核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：过程段错位 / 解析段序乱 / 残字「页」</div>
<div class="box">
<div class="tag">题干（只剩首句）</div>
<div class="badtxt">下面是多项式 x³+y³ 因式分解的部分过程……页</div>
<div class="tag" style="margin-top:8px">解析末尾错位挂题干</div>
<div class="badtxt">第一步～第四步过程 + 三小问问句，全挂在 analysis 末尾</div>
<div class="tag" style="margin-top:8px">段序</div>
<div class="badtxt">答案要点 → 详解 → 才是题干过程，顺序颠倒</div>
</div></div>
<div class="col"><div class="cap good">修后：过程归位题干 / 解析三段重排</div>
<div class="box">
<div class="tag g">题干（四步+三问）</div>
<div>x³+x²y−x²y+y³ → 分组 → x²(x+y)−y(x²−y²) → x²(x+y)−y(x+y)(x−y)<br>(1) 分解方法　(2) 续分解　(3) 分解 8x³−1</div>
<div class="tag g" style="margin-top:8px">答案</div><div>(1) 提公因式/公式/分组；(2) (x+y)(x²−xy+y²)；(3) (2x−1)(4x²+2x+1)</div>
<div class="tag g" style="margin-top:8px">解析三段</div><div>【分析】→【详解】三小问 →【点睛】</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">公式验算</div>
<div class="box">
<div class="tag gray">立方和</div><div>x³+y³=(x+y)(x²−xy+y²) ✓</div>
<div class="tag gray" style="margin-top:8px">立方差</div><div>8x³−1=(2x)³−1=(2x−1)(4x²+2x+1) ✓</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">候选</div><div>阅读题过程段错位 1,003 / 在池 358</div>
<div class="tag gray" style="margin-top:8px">判据</div><div>「阅读以上/解答下列问题/阅读材料/阅读下面」在 analysis 不在 stem</div>
<div class="tag gray" style="margin-top:8px">误伤</div><div>语文阅读题题干是问题、材料另存属正常；数学过程错位须回源确认</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>解析版第 35 页末第 53 题（跨第 36 页答案），答案三空值原本正确，仅记法规范化。<span class="res">只改本题 stem/answer/analysis</span><br>
<b>记法：</b>上标 ³² 保留；负号 −；多项式括号内不空格；【分析】【详解】【点睛】保留。<br>
<b>验收：</b>离线渲染上标落地、三段顺序正确、无错表；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r83_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D473_阅读题过程段错位_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
