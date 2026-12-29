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
sup{font-size:.7em}
</style></head><body>
<h1>D470 答案整段红图错挂题干 + 题干公式丢失（#2132125）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　rid 740276 seq12 幂的乘方逆用　回源解析版第4页核对　库量不变</div>

<div class="row">
<div class="col"><div class="cap bad">修前：红答块图挂题干 / 题干与解析公式丢失</div>
<div class="box">
<div class="tag">题干（公式丢失）</div>
<div class="badtxt">若 ，则 ．【IMG:p740276_p4_2.png】</div>
<div class="tag" style="margin-top:8px">所挂图（答案/详解整段）</div>
<div class="badtxt">红色【答案】27　【分析】…　【详解】∵a<sup>m</sup>=3…　【点睛】…</div>
<div class="tag" style="margin-top:8px">解析（公式空）</div>
<div class="badtxt">解： ，∵ ．∴故答案为：27．</div>
</div></div>
<div class="col"><div class="cap good">修后：caret 重建题干 / 剔错图 / 补解析公式</div>
<div class="box">
<div class="tag g">题干（重建）</div>
<div>若 a<sup>m</sup>=3，则 a<sup>3m</sup>=____．</div>
<div class="tag g" style="margin-top:8px">images</div>
<div>剔错配整段图 → []（文件保留未删）</div>
<div class="tag g" style="margin-top:8px">解析三段</div>
<div>【分析】幂的乘方逆用<br>【详解】∵a<sup>m</sup>=3，∴a<sup>3m</sup>=(a<sup>m</sup>)³=3³=27<br>【点睛】幂的乘方，底数不变指数相乘</div>
<div class="tag g" style="margin-top:8px">答案（不动）</div><div>27</div>
</div></div>
</div>

<div class="row">
<div class="col"><div class="cap gray">同卷连带（本轮未自动改，登记待回源）</div>
<div class="box">
<div class="tag gray">seq11 #2132124</div><div>挂 p4_3 红答块（答案 ±3y；±24xy），has_answer=0</div>
<div class="tag gray" style="margin-top:8px">seq13 #2132126</div><div>挂 p4_1 红答块（答案 5）</div>
<div class="tag gray" style="margin-top:8px">处置</div><div>留台账，待回源逐题重建题干与剔图，不凭解析盲还原</div>
</div></div>
<div class="col"><div class="cap gray">同类扫描口径</div>
<div class="box">
<div class="tag gray">宽口径</div><div>5,322 / 在池 3,975：正文 ≤5 字符 + 单图 + 有答案</div>
<div class="tag gray" style="margin-top:8px">收紧</div><div>868 / 在池 702：排除图示情境词 + 图 &gt;40KB</div>
<div class="tag gray" style="margin-top:8px">误伤</div><div>阴影周长/看图列式/连线/算盘/涂一涂等操作题，图是题干本体</div>
</div></div>
</div>

<div class="note">
<b>回源核对：</b>解析版第 4 页第 12 题黑色题干 `若 a^m=3，则 a^{3m}=____`；验算 a<sup>3m</sup>=(a<sup>m</sup>)³=3³=27 ✓。<span class="res">只改本题 stem/analysis/images</span><br>
<b>记法：</b>变量/复合指数 caret <code>^(m)</code>、<code>^(3m)</code> 渲染 &lt;sup&gt;；常数上标 ²³ 保留；【详解】【点睛】忠实保留。<br>
<b>验收：</b>离线渲染上标落地；golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / opts_bad 892 不变，is_final=0 保留。<br>
<b>回滚：</b><code>_r80_bak</code> 按 field 回写；未动组卷标志。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1180},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D470_答案图挂题干与公式丢失_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
