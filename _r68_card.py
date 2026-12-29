# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from playwright.sync_api import sync_playwright

html="""<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f5f6f8;margin:0;padding:24px;width:1180px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:#666;font-size:13px;margin-bottom:18px}
.row{display:flex;gap:20px}
.col{flex:1;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.cap{padding:10px 14px;font-size:15px;font-weight:700}
.cap.bad{color:#c0392b}.cap.good{color:#279746}
.oldbox,.newbox{padding:18px 20px;font-size:13px;line-height:1.9}
.tag{display:inline-block;background:#fdecea;color:#c0392b;border-radius:4px;padding:1px 8px;font-size:12px;margin-bottom:8px}
.tag.g{background:#eaf7ee;color:#279746}
.line{margin-bottom:6px}
.badtxt{color:#c0392b}
.note{margin-top:16px;background:#fff;border-radius:10px;padding:16px 20px;font-size:13.5px;line-height:1.8}
</style></head><body>
<h1>D458 判断题题干并入下一题 + 水印图挂载 + 解析空（#1968281）</h1>
<div class="sub">2026-12-16　Y7000 本地题库　全库 1,148,277 / 池 663,693　本体与 D 盘副本 #2153120 已回源重建；并入残文与水印入台账，库量不变</div>
<div class="row">
<div class="col"><div class="cap bad">修前：第9题混入第10题残文；018 学科网水印图；解析空</div>
<div class="oldbox">
<div class="tag">旧题干（两道判断合并）</div>
<div class="line badtxt">如果 015(a&gt;1)，那么 016(a) 比 017(1/a) 大（）<br>10 018(水印).如果 019(a&gt;5)，那么 020(|a−5|=5−a)（）</div>
<div class="tag" style="margin-top:14px">旧答案 / 解析</div>
<div class="line badtxt">答案：对　｜　解析：（空）</div>
<div class="tag" style="margin-top:14px">旧图 6 张</div>
<div class="line badtxt">015 016 017 ｜ 018 水印 ｜ 019 020 第10题</div>
</div></div>
<div class="col"><div class="cap good">修后：剥离第10题残文与水印图，保留 015/016/017，补判定依据</div>
<div class="newbox">
<div class="tag g">新题干（第9题）</div>
<div class="line">如果 a&gt;1，那么 a 比 1/a 大（）</div>
<div class="tag g" style="margin-top:14px">新答案</div>
<div class="line">对（√）</div>
<div class="tag g" style="margin-top:14px">新解析</div>
<div class="line">若 a&gt;1，则 a²&gt;1；又 a&gt;0，两边同除以 a 得 a&gt;1/a，故说法正确。</div>
<div class="tag g" style="margin-top:14px">新图 3 张</div>
<div class="line">015(a&gt;1)　016(a)　017(1/a)</div>
</div></div>
</div>
<div class="note">
<b>形态：</b>老 .doc 卷题段切分把第10题并入第9题条目；页脚「来自学科网(ZXXK.COM)」水印被抓成图 018 挂进 images；源卷参考答案只给对错、无逐题解析，analysis 空。<br>
<b>回源核对（WPS COM 抽 .doc）：</b>段10=第9题、段11=第10题、段12=第11题；答案段 `9.√　10.×`。题图判读：015 `a&gt;1`、016 `a`、017 `1/a`、018 水印、019 `a&gt;5`、020 `|a−5|=5−a`。验算：a&gt;1 ⇒ a&gt;1/a 成立（√）；a&gt;5 ⇒ |a−5|=a−5≠5−a（×）。<br>
<b>处置（备份表 <code>_r68_bak</code>）：</b>本体 #1968281 与 D 盘同名副本 #2153120（6 图字节一致、答案段同为 9.√10.×）按同范式重建：剥离水印 018 与第10题图 019/020，保留 015/016/017，补一句判定依据；answer 保留「对」。未做拆题 INSERT/DELETE，第10题无独立槽位，登记台账待整卷重建。<br>
<b>全库扫描：</b>并入残文「中段裸题号」3 条（另 2 条 fill 计算并入 #2237804/#2238515 留台账）；「两个如果」487 条低可信（名言/并列条件）；水印字样 787 题-字段——方括号导流标注与版权行可下一轮正则剥离，行内「学科网」仅 2 条，纯「来源：」2,622 条多为正文出处不自动动。<br>
<b>验收：</b>golden 300 条 281 通过 / 19 失败与基线一致；库量 1,148,277 / pickable 663,693 / opts_bad 892 不变；只改两题 stem/images/analysis，未动组卷标志。<br>
<b>遗留：</b>两卷第10题待拆独立判断；导流标注批量剥离与行内词 2 条列入下一轮。回滚 <code>_r68_bak</code> 按 field 用 old 回写。
</div></body></html>"""

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1228,"height":1500},device_scale_factor=2)
    pg.set_content(html,wait_until="load"); pg.wait_for_timeout(300)
    pg.screenshot(path=r"E:\jin\netclass\data\export\D458_判断题并入下题加水印图_2026-12-16.png",full_page=True)
    b.close()
print("card saved")
