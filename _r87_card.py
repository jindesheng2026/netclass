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
<h1>D477 换元方程组下标/解拍平散落 + .doc 分数系数对象丢失（#2129341、#1968495）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　两题回源 .pdf / .doc 核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前 #2129341：下标/解/答案拍平散落</div>
<div class="box">
<div class="tag">stem</div><div class="badtxt">下标 ₁₂ 与字母分离成行；已知解 x＝2,y＝−1 混入题干；末尾又混入答案 x＝−2020,y＝2021</div>
<div class="tag">answer</div><div class="badtxt">散成多行值，夹入中间式 x+2022＝m，m＝2</div>
<div class="tag">analysis</div><div class="badtxt">整段拍平下标乱序，末带入变式残文 a x+b y＝c，x＝−6</div>
</div></div>
<div class="col"><div class="cap good">修后 #2129341：三段重建</div>
<div class="box">
<div class="tag g">stem</div><div>已知 a₁x+b₁y＝c₁，a₂x+b₂y＝c₂ 的解为 x＝2，y＝−1，求 a₁(x+2022)+b₁(y−2022)＝c₁，a₂(x+2022)+b₂(y−2022)＝c₂ 的解</div>
<div class="tag g">answer</div><div>x＝−2020，y＝2021</div>
<div class="tag g">analysis</div><div>【分析】换元 m=x+2022,n=y−2022 →【详解】m=2,n=−1 →【点睛】整体代换</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap bad">修前 #1968495：分数系数对象丢失</div>
<div class="box">
<div class="tag">stem</div><div class="badtxt">方程 x＋5＝(x＋3)（等号右侧括号前缺系数）</div>
<div class="tag">answer</div><div>x＝－7（留存）</div>
<div class="tag">analysis</div><div class="badtxt">空（同卷口径）</div>
<div class="tag gray" style="margin-top:8px">根因</div><div>MathType 分数对象在 .doc 文本层抽取时丢失</div>
</div></div>
<div class="col"><div class="cap good">修后 #1968495：补回系数</div>
<div class="box">
<div class="tag g">stem</div><div>方程 x＋5＝(1)/(2)(x＋3) 的解是____．</div>
<div class="tag g">answer</div><div>x＝－7（保留全角 －）</div>
<div class="tag g">analysis</div><div>保持空，沿用同卷无解析口径，不补详解</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">验算</div>
<div class="box">
<div class="tag gray">#2129341</div><div>m=x+2022=2、n=y−2022=−1 → x=−2020，y=2021 ✓</div>
<div class="tag gray" style="margin-top:6px">#1968495</div><div>去分母 2(x+5)=x+3 → 2x+10=x+3 → x=−7 ✓</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">A 大括号/下标拍平</div><div>6,073 / 在池 1,056（í/î/ì/ï 乱码，承 D457/D461 台账）</div>
<div class="tag gray" style="margin-top:6px">B 括号前丢系数</div><div>收紧 50 / 在池 0；宽口径 864 多为单位换算、看图列式、配方、向量、函数误伤</div>
</div></div>
</div>

<div class="note">
<b>连带：</b>rid 739534 #2126898 同属大括号拍平桶（乱码+水印+下题残文+IMG），is_final=0，登记待整卷回源重建。<span class="res">只改本题 stem/answer/analysis</span><br>
<b>记法：</b>下标 ₁₂（渲染 sub）；系数分数 (1)/(2)（渲染 mfrac）；等号 ＝；负号 −（答案沿用全角 －）。<br>
<b>验收：</b>离线渲染下标/分式落地、无错表、无残文；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r87_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1320},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D477_换元方程组拍平与系数丢失_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
