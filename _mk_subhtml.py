# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app
cases=[(u'#1255674 C', u'x₁＝0，x₂＝﹣2'),(u'#1254487 A', u'x₁＞x₂'),
       (u'#1740890 B', u'm＜x₁＜x₂＜n'),(u'#1052811 C', u'x₁＜0，x₂＜0'),
       (u'#2158802 B', u'x₁²-2x₁=0'),(u'对照 ax²', u'ax²+bx+c＝0')]
rows=''
for tag,t in cases:
    rows+=u'<tr><td class="t">%s</td><td class="old">%s</td><td class="arr">→</td><td class="new">%s</td></tr>'%(tag,t,app._subtags(t))
page=u'''<!doctype html><meta charset="utf-8">
<style>body{font-family:"Microsoft YaHei",sans-serif;font-size:15px;margin:0;padding:18px;background:#fff}
h3{margin:0 0 4px;font-size:16px}
.sub{color:#888;font-size:12px;margin:0 0 12px}
table{border-collapse:separate;border-spacing:0 10px}
td{padding:4px 10px;vertical-align:middle}
.t{color:#555;width:96px}
.old{background:#fff1f0;border:1px solid #f5c2c0;color:#b3261e;border-radius:4px}
.new{background:#f0f8ef;border:1px solid #bfdcc0;color:#1e6b2e;border-radius:4px}
.arr{color:#888}
</style>
<h3>Unicode 下标直接显示（左）vs 转 &lt;sub&gt; 后（右）</h3>
<p class="sub">同一个字符 U+2081/U+2082，在微软雅黑里没有字形，左边靠浏览器回退字体拼出对齐不稳的小数字；右边交给 &lt;sub&gt; 跟正文字体走。</p>
<table>%s</table>'''%rows
open(r'E:\jin\netclass\data\export\_sub_preview.html','w',encoding='utf-8').write(page)
print('ok')
