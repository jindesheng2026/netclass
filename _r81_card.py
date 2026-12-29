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
<h1>D471 分类讨论题题干变量丢失 + 答案/解析串入下题（#2259557）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 731821 seq69 有理数分类讨论　回源解析版第11页第7题核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：变量错位 / 答案解析挂第8题 / 全负符号错</div>
<div class="box">
<div class="tag">题干（变量丢失）</div>
<div class="badtxt">(1)当 &lt;0 时，若&gt;0,&lt; ，则 + ____0；<br>(2)…b c_____ a___ b__0；<br>(3)…非零有理数，则 + + =____</div>
<div class="tag" style="margin-top:8px">答案（串第8题）</div>
<div class="badtxt">a 3 b或 c 1…∴8. 计算：(1) 3/2×(−2/3)…(4)…</div>
<div class="tag" style="margin-top:8px">解析（串第8题+符号错）</div>
<div class="badtxt">全负数时 = 3（应为 −3）；末尾挂第8题题面与整段解析</div>
</div></div>
<div class="col"><div class="cap good">修后：三小问重建 / 答案三空 / 四种情形齐全</div>
<div class="box">
<div class="tag g">题干（重建）</div>
<div>(1) ab&lt;0，b&gt;0，|a|&lt;|b|，a+b____0；<br>(2) abc&lt;0，ab&gt;0，c____0；<br>(3) 非零有理数，a/|a|+b/|b|+c/|c|=____</div>
<div class="tag g" style="margin-top:8px">答案</div><div>&gt;；&lt;；±3 或 ±1</div>
<div class="tag g" style="margin-top:8px">解析四种情形</div>
<div>全正 3／全负 −3／两正一负 1／两负一正 −1，故 ±3 或 ±1</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">护栏缺口：绝对值竖线误转表</div>
<div class="box">
<div class="tag gray">触发</div><div>绝对值右竖线后接空格（|c| 中有）被 \\|\\s 当成列分隔，整段解析拆成错表</div>
<div class="tag gray" style="margin-top:8px">本题绕开</div><div>绝对值后不留空格：|c|中有、|c|的值，离线复核无 &lt;table&gt;</div>
<div class="tag gray" style="margin-top:8px">遗留</div><div>未改渲染层；护栏识别 /|字母|、|字母| 包络列入后续</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">候选</div><div>783 / 在池 280（数学 782、物理 1；解析 374、题干 409）</div>
<div class="tag gray" style="margin-top:8px">误伤</div><div>真数据表、网校水印 X|k|b|、向量模两侧空格正常情形</div>
<div class="tag gray" style="margin-top:8px">处置</div><div>须离线渲染确认散架再改，不自动批量剔</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>解析版第 11 页第 7 题，答案 `&gt;；&lt;；±3 或 ±1`；验算 a+b&gt;0、c&lt;0、分类和为 ±3 或 ±1 ✓。<span class="res">只改本题 stem/answer/analysis</span><br>
<b>记法：</b>绝对值分式线性化 `a/|a|`；变量指数 caret；源卷【解析】用词保留。<br>
<b>验收：</b>离线渲染绝对值分式落地、无错表；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r81_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D471_分类讨论题残缺与串题_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
