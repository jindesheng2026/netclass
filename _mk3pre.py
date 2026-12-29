# -*- coding: utf-8 -*-
rows=[
 (u'#1888689  PDF 分式拆成上下行',
  u'从盒中随⏎<b>3 x</b>⏎机取出一枚棋子，如果它是黑棋的概率是 ，则 的值为 ．⏎<b>8 y</b>',
  u'…从盒中随机取出一枚棋子，如果它是黑棋的概率是 <b>3/8</b> ，则 <b>x/y</b> 的值为 ______ ．',
  u'答案「5⏎3」→ <b>3/5</b>；原卷解析版第 33 页。'),
 (u'#1950259  答案整段接到别的题上',
  u'题干问「写出图中所有三角形」（4 小问）⏎答案却是「AC＝BE，AC∥BE；AD 取值范围 1＜AD＜4」<br><i>—— 那是全等三角形那道的答案，末尾还挂着「页」字</i>',
  u'（1）△ABD、△ADC、△BDC、△ABC；（2）BCD，ACB；⏎（3）∠BAD、∠ABD、∠ADB；AB、AD、BD；（4）ABC．',
  u'按原卷解析版第 10 页重写。'),
 (u'#1291467  整页截图当行内图 + 分式 1/2 丢失',
  u'画出ABC 先向右平移 <b>[整页截图]</b> 6 格<br>面积式：3×5﹣ <b>2×4</b>﹣ 1×5﹣ 1×3＝7（三处 1/2 全丢）',
  u'画出△ABC 先向右平移 6 格<br>面积式：3×5﹣ <b>1/2×2×4</b>﹣ 1/2×1×5﹣ 1/2×1×3＝7',
  u'截图是「平移」到「6 格」之间的一整片正文（带水印），不是题干正文。'),
]
tr=''
for tag,old,new,note in rows:
    tr+=u'<tr><td class="tag">%s</td><td class="old">%s</td><td class="arr">→</td><td class="new">%s</td><td class="note">%s</td></tr>'%(tag,old.replace(u'⏎','<br>'),new.replace(u'⏎','<br>'),note)
tpl=u'''<!doctype html><meta charset="utf-8">
<style>
body{font-family:"Microsoft YaHei",sans-serif;font-size:13px;margin:0;padding:16px;background:#fff;width:1180px}
h3{margin:0 0 12px;font-size:16px}
table{border-collapse:collapse;width:100%}
td{border-top:1px solid #e5e7eb;padding:8px 10px;vertical-align:top;line-height:1.65}
.tag{width:200px;color:#1b41a8;font-weight:600}
.old{background:#fff1f0;color:#7a1a14;width:300px}
.new{background:#f0f8ef;color:#14532d;width:300px}
.arr{width:20px;color:#888;text-align:center}
.note{color:#555;font-size:12px}
</style>
<h3>三题三种错法：分式拆行 / 答案串台 / 整页截图当行内图</h3>
<table>__ROWS__</table>'''
open(r'E:\jin\netclass\data\export\_q3pre.html','w',encoding='utf-8').write(tpl.replace('__ROWS__',tr))
print('ok')
