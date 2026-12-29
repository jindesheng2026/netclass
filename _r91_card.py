# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1240px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.col{background:#fff;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.08);margin-bottom:16px;overflow:hidden}
.head{padding:10px 16px;font-size:15px;font-weight:700;background:#eef4ff;color:#2b6cb0}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th,td{border-top:1px solid #eee;padding:8px 12px;vertical-align:top;line-height:1.7}
th{color:#777;font-weight:600;text-align:left;width:96px}
.bad{color:#c0392b}.good{color:#279746}
.tag{display:inline-block;background:#f0f0f0;color:#555;border-radius:4px;padding:1px 7px;font-size:11px;margin-right:6px}
.note{background:#fff;border-radius:10px;padding:16px 20px;font-size:13px;line-height:1.9}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
</style></head><body>
<h1>D481 根式/平方根公式拍平丢失 · 行内标签放大 · D449 三档分流（3 题已修 + 台账）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　备份 _r91_bak / _p07_bak　golden 281 通过 / 19 失败 基线一致　库量 1,148,277 / opts_bad 892 / 在池 44,389 不变</div>

<div class="col"><div class="head">本轮已修 3 题（回源核对 → 备份回填 → 渲染核对）</div>
<table>
<tr><th>#1293744</th><td><span class="tag">fill</span><span class="bad">修前：被开方数 8/27 丢失；答案只剩分母 3；解析分式两行散落</span><br><span class="good">修后：(8)/(27) 的立方根；答案 (2)/(3)．；解析【分析】【详解】【点睛】重建　(2/3)³=8/27 ✓</span></td></tr>
<tr><th>#1955370</th><td><span class="tag">solve</span><span class="bad">修前：±1/3、1/9 分式丢失；答案只剩分母 9；末尾带「题型四」残文</span><br><span class="good">修后：平方根是 ±(1)/(3) 的数；答案 (1)/(9)．；剔标题残文　(±1/3)²=1/9 ✓</span></td></tr>
<tr><th>#1288704</th><td><span class="tag">choice</span><span class="bad">修前：A(a,1)/B(−4,b)/a+b 与选项公式图被放大到 90px</span><br><span class="good">修后：7 图文字化，选项 5 / −5 / 3 / 1，images 清空　a=2、b=−1，a+b=1 → D ✓</span></td></tr>
</table></div>

<div class="col"><div class="head">D449 批次 589 道三档分流（保留出池，未批量解除标记）</div>
<table>
<tr><th>A 优先核对</th><td><span class="good">221</span>　答案有效 + 有解析 + 选项无硬性乱码；符号层或仍有分式/下标散落，回源核对通过后再解除</td></tr>
<tr><th>B 补答案解析</th><td><span class="tag">176</span>　无答案或无解析，回源时一并补全</td></tr>
<tr><th>C 回源重建</th><td><span class="bad">192</span>　cmap 私用区 / 大括号乱码 / 选项挤两方程 / 选项数异常 / 题干过短，不可自动复原</td></tr>
</table></div>

<div class="col"><div class="head">扫描台账（宽口径留底，误伤重，须回源甄别，未自动改库）</div>
<table>
<tr><th>根式被求数丢失</th><td>63　题干以「的立方根/平方根/…」开头，质量较高，优先回源</td></tr>
<tr><th>根式答案散落</th><td>132　答案单数字 + 解析孤立数字；误伤计算题/新定义题</td></tr>
<tr><th>填空入空·尾部</th><td>6,027　误伤：选项字母、题干固有数字、选项标号、计算题答案</td></tr>
<tr><th>填空入空·中段</th><td>724　误伤：题干相同数字、选择题选项；真多空中间位答案仅少数</td></tr>
</table></div>

<div class="note">
<b>渲染层待评估：</b>D257「宽扁整式按位图高 50~90px」未区分一行整式与行内短标签；批量优化需补墨迹字符数/外框宽高比判据，先 golden 回归再放量。<span class="res">本轮数据层文字化本题，未改全局判据</span><br>
<b>记法：</b>分数 (分子)/(分母) → mfrac；平方根 ±(1)/(3)、立方根 ∛a；负号 −；行内坐标 A(a,1)；图文件保留 media 不删。<br>
<b>验收：</b>离线渲染分式落地、被求数齐全、无标题残文、无大图；golden 300 条 281 通过 / 19 失败与基线一致；is_final=0 保留。<br>
<b>回滚：</b><code>_r91_bak</code> 按 field/id 用 old 回写；<code>_p07_bak</code> 仅 opts_bad/txt_reason 可回滚。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1280,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D481_根式拍平_行内标签放大_D449分流_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
