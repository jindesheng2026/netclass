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
<h1>D476 整题题干/答案只剩公式图、解析空（#1967995）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 738552 seq17 连等方程组　回源 .doc 第三大题第17题核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：题干/答案落图、解析空</div>
<div class="box">
<div class="tag">stem</div><div class="badtxt">【IMG:p738552_020.png】（文字要求丢失）</div>
<div class="tag">answer</div><div class="badtxt">【IMG:p738552_033.png】（未文本化）</div>
<div class="tag">analysis</div><div class="badtxt">空</div>
<div class="tag gray" style="margin-top:8px">根因</div><div>MathType 对象在 .doc 文本层抽取时丢失</div>
</div></div>
<div class="col"><div class="cap good">修后：公式文本化 + 解析补全</div>
<div class="box">
<div class="tag g">stem</div><div>解方程组：(3x+2y)/(3)＝(5y+12x)/(3)＝−1．</div>
<div class="tag g">answer</div><div>x＝1，y＝−3（剔答案图 033，文件保留）</div>
<div class="tag g">analysis</div><div>【分析】连等拆两方程联立 →【解答】消元得 x＝1，y＝−3</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">消元验算</div>
<div class="box">
<div class="tag gray">拆方程</div><div>3x+2y＝−3；12x+5y＝−3</div>
<div class="tag gray" style="margin-top:6px">①×4−②</div><div>3y＝−9 → y＝−3；代入① → x＝1</div>
<div class="tag gray" style="margin-top:6px">回代②</div><div>12−15＝−3 ✓</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">候选</div><div>整题公式图/答案图/解析空 16 / 在池 0</div>
<div class="tag gray" style="margin-top:8px">判据</div><div>stem 去 IMG 后为空、answer 为 IMG、analysis 空</div>
<div class="tag gray" style="margin-top:8px">误伤/连带</div><div>多为 .doc MathType 落图 + 同卷双份残副本；须回源逐题重建，不凭图盲写</div>
</div></div>
</div>

<div class="note">
<b>卷级连带：</b>rid 738552 #1967993/#1967994/#1967996/#1967997；副本 rid 741203 #2152893–2152896 / #2217126–2217129 同形态，登记待整卷回源重建。<span class="res">只改本题 stem/answer/analysis/images</span><br>
<b>记法：</b>整式分数 (分子)/(分母)；等号 ＝；负号 −；题干公式图 020 保留作参照。<br>
<b>验收：</b>离线渲染分式 mfrac 落地、无错表；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r86_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D476_整题公式图答案图解析空_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
