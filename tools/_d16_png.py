# -*- coding: utf-8 -*-
"""D16 能力评估图：六项能力落地状态 + 关键指标前后 + 无答案分因"""
import os
ROOT = r'E:\jin\netclass'
OUT = os.path.join(ROOT, 'data', 'export', 'd16_kpi.png')
HTML = os.path.join(ROOT, 'data', 'export', 'd16_kpi.html')
os.chdir(ROOT)

ITEMS = [
    ('run 级结构保留', '未落地', 'docx 仍按「段→行字符串」抽取（textkit.py:_para_text）'),
    ('OMML 公式解析', '已有', 'textkit _lin_math 线性化 oMath'),
    ('切分状态机+全局约束', '未落地', 'parse_lines 是规则串联，无显式状态'),
    ('同源卷交叉校验', '工具层', 'tools 51 处；主流程未接'),
    ('坐标绑定图/双栏', 'PDF侧有坐标', 'textkit 77 处 bbox；双栏未启用（D50 进行中）'),
    ('golden 集', '已建 58 卷', 'A 类 36 卷 + 上标 300 条，改解析器前必跑'),
    ('边界日志', '已跑通', '4,362 卷 JSON 已落盘（PARSER_TRACE）'),
]
OK = ('已有', '已建 58 卷', '已跑通', 'PDF侧有坐标', '工具层')
BAR = [
    ('golden A 类通过', 33, 36, '卷', '36/36，改前 33/36'),
    ('上标归一化', 281, 300, '条', '281/300'),
    ('七年级卷数', 2844, 4543, '卷', '+59.7%'),
    ('七年级题量', 60167, 54784, '题', '−9.0%（含去重）'),
    ('七年级有答案', 39709, 31174, '答', '−21.5%'),
]

rows = ''.join(
    '<tr><td class="n">' + a + '</td><td class="s ' + ('ok' if b in OK else 'no') + '">' + b +
    '</td><td class="d">' + c + '</td></tr>' for a, b, c in ITEMS)

bars = ''
for name, old, new, unit, note in BAR:
    w1 = 100.0 * old / max(old, new)
    w2 = 100.0 * new / max(old, new)
    bars += ('<div class="b"><div class="bn">' + name + '</div><div class="bt">'
             '<div class="b1" style="width:' + ('%.1f' % w1) + '%">' + str(old) + unit + '</div>'
             '<div class="b2" style="width:' + ('%.1f' % w2) + '%">' + str(new) + unit + '</div></div>'
             '<div class="bc">' + note + '</div></div>')

reason = [(792, '没找到答案区（15,866 题；抽样 27% 原文其实有答案）'),
          (102, '学生版路由关掉答案区（28 卷名带「答案」字样）'),
          (71, '找到答案区但配不上/格式未见过')]
rs = ''
tot = sum(x[0] for x in reason)
for n, t in reason:
    rs += ('<div class="r"><span class="rn">' + str(n) + ' 卷</span>'
           '<div class="rb" style="width:' + ('%.0f' % (900.0 * n / tot)) + 'px"></div>'
           '<span class="rt">' + t + '</span></div>')

html = '''<html><meta charset="utf-8"><style>
body{margin:0;background:#f6f7fb;font-family:"Microsoft YaHei",sans-serif;color:#1f2330}
.wrap{padding:26px 32px}
h1{font-size:23px;margin:0 0 4px}
.sub{color:#727b8c;font-size:13px;margin-bottom:18px}
.grid{display:flex;gap:16px}
.card{background:#fff;border-radius:12px;padding:16px 18px;box-shadow:0 2px 10px rgba(30,40,70,.07)}
.card h2{font-size:14px;margin:0 0 10px;color:#2b3348}
table{border-collapse:collapse;width:100%;font-size:12.5px}
td{padding:7px 4px;border-bottom:1px solid #eef0f5;vertical-align:top}
.n{font-weight:600;white-space:nowrap;width:142px}
.s{white-space:nowrap;width:84px}
.s.ok{color:#0a8f4c}.s.no{color:#c0392b}
.d{color:#606a7c}
.left{flex:1.12}.right{flex:1}
.b{margin-bottom:13px}
.bn{font-size:12.5px;margin-bottom:5px;color:#39415a}
.bt{display:flex;height:19px;border-radius:6px;overflow:hidden;background:#eceff5}
.b1{background:#c9cfdc;color:#fff;font-size:10.5px;display:flex;align-items:center;justify-content:center}
.b2{background:#3f7be0;color:#fff;font-size:10.5px;display:flex;align-items:center;justify-content:center}
.bc{font-size:11px;color:#7b8497;margin-top:2px}
.r{display:flex;align-items:center;font-size:12px;margin:8px 0}
.rn{width:62px;color:#2b3348;font-weight:600}
.rb{height:9px;background:#e8b04b;border-radius:5px;margin-right:8px}
.rt{color:#5d6779}
.kpi{display:flex;gap:10px;margin-bottom:15px}
.k{flex:1;background:#243049;color:#fff;border-radius:10px;padding:11px 14px}
.k b{display:block;font-size:18px}
.k span{font-size:11px;opacity:.78}
</style><div class="wrap">
<h1>解析器能力评估（D16）</h1>
<div class="sub">2026-12-10 · 七年级数学 4,543 卷重解析 + golden 58 卷回归 + 边界日志 4,362 卷</div>
<div class="kpi">
 <div class="k"><b>1,047,091</b><span>全库题量</span></div>
 <div class="k"><b>53.3%</b><span>全库有答案占比</span></div>
 <div class="k"><b>36/36</b><span>golden A 类全绿</span></div>
 <div class="k"><b>234 卷</b><span>仍在闸口的可救题</span></div>
</div>
<div class="grid">
<div class="card left"><h2>六项能力落地状态</h2><table>''' + rows + '''</table></div>
<div class="card right"><h2>关键指标前后（灰=改前，蓝=改后）</h2>''' + bars + '''</div>
</div>
<div class="card" style="margin-top:16px"><h2>937 卷无答案的真实分因（边界日志首次给出）</h2>''' + rs + '''
<div class="bc" style="margin-top:6px">结论：损失主要在「答案区没被识别」；937 卷里 75% 卷名不含答案字样（学生版），真正可能丢答案的约 234 卷。</div></div>
</div>'''
open(HTML, 'w', encoding='utf-8').write(html)

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1180, 'height': 380})
    pg.goto('file:///' + HTML.replace('\\', '/'))
    pg.wait_for_timeout(400)
    pg.screenshot(path=OUT, full_page=True)
    b.close()
print('->', OUT)
