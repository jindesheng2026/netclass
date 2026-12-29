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
<h1>D474 选项 D 尾部串入下一大题标题残文（#1864612）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 732349 seq53 尺规作等角排序题　回源学生版第12页核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：D 选项挂入大题标题</div>
<div class="box">
<div class="tag">A</div><div>①﹣②﹣③﹣④</div>
<div class="tag">B</div><div>③﹣②﹣④﹣①</div>
<div class="tag">C</div><div>④﹣①﹣③﹣②</div>
<div class="tag">D（混入）</div>
<div class="badtxt">④﹣③﹣①﹣② 二十四．生活中的平移现象（共 1 小题）</div>
</div></div>
<div class="col"><div class="cap good">修后：D 选项剔残文</div>
<div class="box">
<div class="tag g">A</div><div>①﹣②﹣③﹣④</div>
<div class="tag g">B</div><div>③﹣②﹣④﹣①</div>
<div class="tag g">C</div><div>④﹣①﹣③﹣②</div>
<div class="tag g">D</div><div>④﹣③﹣①﹣②</div>
<div class="tag g" style="margin-top:8px">答案</div><div>C（④①③②），与源卷一致</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">作图顺序验算</div>
<div class="box">
<div class="tag gray">④</div><div>以 O 为圆心画弧交 OA/OB 于 E、F</div>
<div class="tag gray" style="margin-top:6px">①</div><div>以 C 为圆心 OE 长画弧交 OB 于 M</div>
<div class="tag gray" style="margin-top:6px">③</div><div>以 M 为圆心 EF 长画弧交弧 MN 于 D</div>
<div class="tag gray" style="margin-top:6px">②</div><div>作射线 CD，∠BCD＝∠AOB</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">候选</div><div>选项混入大题标题 59 / 在池 8</div>
<div class="tag gray" style="margin-top:8px">判据</div><div>选项内出现「（共 N 小题）」或「一、/二、选择|填空|解答…」分隔标题</div>
<div class="tag gray" style="margin-top:8px">误伤</div><div>讲义章节标签【题型二：…】、知识点标签承 §D464 既有台账；题干 IMG 夹杂属叠加形态</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>学生版第 12 页第 53 题，D 原文 `④-③-①-②`；「二十四．生活中的平移现象（共 1 小题）」是下一大题独立标题。<span class="res">只改本题 options</span><br>
<b>记法：</b>连接符沿用库内 `﹣`；弧上两点 Unicode 数学斜体保留；题干四步与配图 p12_1 不动。<br>
<b>验收：</b>离线渲染四选项干净、配图正常；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r84_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D474_选项混入大题标题_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
