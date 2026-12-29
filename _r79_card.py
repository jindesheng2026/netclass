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
.cap.bad{color:#c0392b}.cap.good{color:#279746}
.box{padding:14px 18px;font-size:13px;line-height:1.9}
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:6px}
.tag.g{background:#eaf7ee;color:#279746}
.badtxt{color:#c0392b}
.note{background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
.mradic{text-decoration:underline}
</style></head><body>
<h1>D469 表格数据填空拍平残文 + 答案根式漏项 + 解析缺段（#1283556）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 26691 seq17 代数式求值　回源解析版第18页核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：表格拍平残文 / 答案漏根式 / 解析仅点评</div>
<div class="box">
<div class="tag">题干（行列丢失）</div>
<div class="badtxt">根据表中的数据填空：<br>代数式 2x+1<br>结果<br>x<br>1 3 1 1）</div>
<div class="tag" style="margin-top:8px">答案（第二空漏 √2）</div>
<div class="badtxt">8，2 ，2．</div>
<div class="tag" style="margin-top:8px">解析（缺分析/解答）</div>
<div class="badtxt">【点评】本题考查了算术平方根和立方根…</div>
</div></div>
<div class="col"><div class="cap good">修后：文字重建题干 / 答案 2√2 / 三段齐全</div>
<div class="box">
<div class="tag g">题干（两行关系）</div>
<div>当 x＝1 时，2x+1＝3，<span class="mradic">√x</span>＝1，<span class="mradic">³√x</span>＝1；<br>当 2x+1＝17 时，x＝____，<span class="mradic">√x</span>＝____，<span class="mradic">³√x</span>＝____．</div>
<div class="tag g" style="margin-top:8px">答案</div>
<div>8，2<span class="mradic">√2</span>，2</div>
<div class="tag g" style="margin-top:8px">解析三段</div>
<div>【分析】先算 x 再求算术平方根和立方根<br>【解答】∵2x+1=17，∴x=8，√x=√8=2√2，³√8=2<br>【点评】…（保留）</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>解析版第 18 页答案 <code>8，2√2，2</code>；验算 x=8，√8=2√2，³√8=2 ✓。<span class="res">只改本题 stem/answer/analysis</span><br>
<b>记法：</b>平方根 <code>√(n)</code>；立方根根指数上标前置 <code>³√(n)</code>，渲染层落地 mrad；负号沿用 −。<br>
<b>同类口径：</b>表格拍平承 <code>表格拍平_候选_20261214.csv</code>；解析缺段承 <code>解析缺分析解答候选_20261216.csv</code>；答案漏化简须回源核对，不单列宽台账。<br>
<b>验收：</b>离线渲染根式上划线落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r79_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1080},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D469_表格拍平与根式漏项_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
