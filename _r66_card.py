# -*- coding: utf-8 -*-
import sys, os, base64
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
after=b64(r"E:\jin\netclass\data\export\_r66_after.png")

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
img{width:100%;display:block}
.oldbox{padding:18px 20px;font-size:13px;line-height:1.9}
.oldbox .tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}
.oldbox .line{margin-bottom:6px}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
</style></head><body>
<h1>D456 两道题被合并 + 答案解析串行到同卷他题（#1786097）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　本题回源重建为题4；整卷其余错位条入台账待重建，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：题3填空残文混入题4选择；答案 A 错；解析配成他题 45° 模型</div>
<div class="oldbox">
<div class="tag">旧题干（题3箭头循环填空 + 题4旋转选择 两段合并）</div>
<div class="line">下面摆放的图案…第2023个图案与第1至第4个中的第____个箭头方向相同(填序号). 【IMG:003】 知识点2… 4如图,将△ABC绕点A顺时针旋转到△ADE…结论不一定成立的是()</div>
<div class="tag" style="margin-top:14px">旧答案（错）</div>
<div class="line">A</div>
<div class="tag" style="margin-top:14px">旧解析（能力提升3：正方形 ∠EAF=45° 模型，BE=2，与本题无关）</div>
<div class="line">△ADF≌△ABG…GE=FE…解得 x=2，即 BE=2. 故选A.</div>
</div></div>
<div class="col"><div class="cap good">修后：回源题号对齐重建为题4，答案 C，解析为本题旋转全等结论</div><img src="__A__"></div>
</div>
<div class="note">
<b>形态：</b>同卷基础过关题段被合并——题3（箭头循环填空，答案 3，图 003）与题4（△ABC 绕 A 旋转到 △ADE 选择）并入一条；答案错标 A；解析整段配成同卷能力提升第3题（正方形内 ∠EAF=45°，△ADF≌△ABG，BE=2）。整卷 8 道基础题的答案解析整体后移、串行到能力提升段。<br>
<b>处置（本题回源 docx 重建，备份表 <code>_r66_bak</code>）：</b>按源文档题目段与答案段题号一一对应，本题重建为题4：题干取题4、选项拆 A–D、答案 <code>C</code>（BC∥AE 不一定成立）、解析取源 [50][51]、配图留 004。验算：旋转全等 ⇒ ∠ABC=∠ADE、BC=DE、AC 平分∠BAE 均成立，BC∥AE 不一定成立 ✓。题3在库内无独立槽位，登记台账待拆出；未做 INSERT/DELETE 结构动作。<br>
<b>全库硬信号扫描（台账 <code>题段切分缺陷候选_20261216.csv</code>）：</b>A 选择题混入填空下划线 12,544（低可信，多选一填空式）；<b>B 填空题带选项 362（题型误判，较硬）</b>；C 题干双选择问号 8,001（低可信，一题多问）；<b>D 解析/答案末尾混小节段名 671（较硬，如末尾挂“B 能力提升练”标题）</b>。B/D 候选待回源核验，不批量自动改。本卷逐条对照见 <code>题段错位串行_台账_20261216.csv</code>。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；只改本题 stem/options/answer/analysis/images，未动 pickable/is_final/opts_bad/has_answer。<br>
<b>遗留：</b>本卷其余 7 条（题1/2/5/6/7/8）答案错、解析串行或缺答案解析，待整卷回源重建或重解析；题3待拆为独立填空题。
</div></body></html>"""
html=html.replace("__A__",after)

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D456_题段错位解析串行_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
