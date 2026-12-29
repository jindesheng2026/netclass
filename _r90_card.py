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
th{color:#777;font-weight:600;text-align:left;width:90px}
.bad{color:#c0392b}.good{color:#279746}
.tag{display:inline-block;background:#f0f0f0;color:#555;border-radius:4px;padding:1px 7px;font-size:11px;margin-right:6px}
.note{background:#fff;border-radius:10px;padding:16px 20px;font-size:13px;line-height:1.9}
.res{display:inline-block;background:#eef4ff;color:#2b6cb0;border-radius:4px;padding:2px 10px;font-size:12px;margin-left:8px}
</style></head><body>
<h1>D479 / D480 答案入题干 · 答案图入题干 · 连比/位似/向量公式散落（7 题）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　备份 _r89_bak(8) / _r90_bak(11)　golden 281 通过 / 19 失败 基线一致　库量 1,148,277 / opts_bad 892 不变</div>

<div class="col"><div class="head">D479　答案入题干 / 答案图 / 连比散落</div>
<table>
<tr><th>#1749805</th><td><span class="tag">fill</span><span class="bad">修前：边数为 十（答案「十」填进空格）</span><br><span class="good">修后：边数为 ．　answer 十．　验算 360÷36=10 ✓</span></td></tr>
<tr><th>#1749801</th><td><span class="tag">fill</span><span class="bad">修前：此多边形是 十 边形（同卷紧邻同款）</span><br><span class="good">修后：此多边形是 边形　answer 十．　(n−2)180+360=1800 → n=10 ✓</span></td></tr>
<tr><th>#1702090</th><td><span class="tag">fill</span><span class="bad">修前：题干挂答案图 4/9，answer 仅剩句号</span><br><span class="good">修后：删题干答案图；answer (4)/(9)．；解析 4/9 转文本，树状图保留　9 种取 4 种 → 4/9 ✓</span></td></tr>
<tr><th>#1924192</th><td><span class="tag">solve</span><span class="bad">修前：a/2=b/3=c/5 分子上行、分母 2 3 5 落第二行；末挂整段红图副本</span><br><span class="good">修后：(a)/(2)=(b)/(3)=(c)/(5)；去下行残片与截图　k=2 → a=4,b=6,c=10 ✓</span></td></tr>
</table></div>

<div class="col"><div class="head">D480　选项串残文 / 位似多选 / 二次函数多结论 / 向量散落</div>
<table>
<tr><th>#1887538</th><td><span class="tag">choice</span><span class="bad">修前：D 选项串入第 2 题「计算：3×√2=（）」</span><br><span class="good">修后：options −2 / 0 / 1 / 2，answer A　−2&lt;0&lt;1&lt;2 ✓</span></td></tr>
<tr><th>#1928054</th><td><span class="tag">choice</span><span class="bad">修前：①–④ 分式拍平、下标残片；末挂整段红图 + 下题 A′B′C′ 残文</span><br><span class="good">修后：四结论分式重建；去红图与残文　OA:OD=1:3，①③正确 → B ✓</span></td></tr>
<tr><th>#1893279</th><td><span class="tag">fill</span><span class="bad">修前：表格两行、y₁y₂/x² 散落、方程组与 Δ=2² 拍平；末带下题残文 k</span><br><span class="good">修后：三段重建，坐标系图保留　a=−1,b=−2,c=8，①②④ ✓</span></td></tr>
<tr><th>#1896569</th><td><span class="tag">fill</span><span class="bad">修前：向量残成 uuurAB/ar/br，1/2 散落成 b₂；末带页码 + 空白残图</span><br><span class="good">修后：AD⃗=a⃗+(1)/(2)b⃗；去空白残图　D 为 BC 中点 ✓</span></td></tr>
</table></div>

<div class="note">
<b>同类台账（宽口径留底，回源甄别，未自动改）：</b>填空答案入空 8,172/在池 4,461；答案图入题干 67,523/在池 27,595；连比散落 2,033/在池 487；选项串残文 14,392/在池 8,922；向量散落 3,207/在池 2,835。<span class="res">误伤重，真缺陷须回源逐题重建</span><br>
<b>记法：</b>分数 (分子)/(分母) → mfrac；下标 ₁₂ → &lt;sub&gt;；向量组合箭头 ⃗ 跟字母；负号 −；答案图/红图副本/空白残图只去引用不删文件。<br>
<b>验收：</b>离线渲染 mfrac/sub/箭头/上标落地，无下题残文与副本图；golden 300 条 281 通过 / 19 失败与基线一致；is_final=0 保留，未动组卷标志。<br>
<b>回滚：</b><code>_r89_bak</code> / <code>_r90_bak</code> 按 field/id 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1280,"height":1400},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D479-D480_答案入题干与公式散落_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
