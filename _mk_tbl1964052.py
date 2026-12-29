# -*- coding: utf-8 -*-
import sys, html
sys.path.insert(0,r'E:\jin\netclass')
import app, db
BEFORE=(u'甲、乙、丙、丁四名运动员参加射击项目选拔赛，每人射击 12 次，成绩的平均数 （单位：\n'
        u'环）和方差 2如下表：\n甲 乙 丙 丁\n/环 9.4 9.4 8.2 8.5\n2 0.17 0.46 0.16 2.85\n'
        u'根据表中数据，你认为应该推荐运动员________去参赛，更有把握赢得比赛．')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=tuple(c.execute('select stem from questions where id=?',[1964052]).fetchone())[0]
with app.app.test_request_context('/'):
    aft=app.render_q(cur, 738430, opt=False)
hp=r'E:\jin\netclass\data\export\_tbl1964052.html'
page='''<!doctype html><meta charset="utf-8">
<style>
body{margin:0;padding:22px 26px;background:#fff;font-family:"Microsoft YaHei",sans-serif;color:#222}
h1{font-size:19px;margin:0 0 4px}
.sub{font-size:12.5px;color:#777;margin-bottom:16px}
.row{display:flex;gap:22px;align-items:flex-start}
.box{flex:1;border:1px solid #e3e3e3;border-radius:8px;padding:14px 16px;position:relative}
.box:before{position:absolute;top:-11px;left:14px;font-size:12px;padding:1px 8px;border-radius:9px;color:#fff}
.b1:before{content:"改前：表格拍平成文本行，行名/列头丢失";background:#c0392b}
.b2:before{content:"改后：竖线表 → 真表格";background:#1e8449}
pre{font-family:Consolas,monospace;font-size:13.5px;line-height:1.75;margin:0;white-space:pre-wrap;color:#333}
.q{font-size:15px;line-height:1.85}
table.q-table{border-collapse:collapse;margin:10px 0}
table.q-table th,table.q-table td{border:1px solid #9aa;padding:7px 16px;font-size:15px}
table.q-table th{background:#eef3f7}
.note{margin-top:16px;font-size:12.5px;color:#555;background:#fbf7e8;border-left:3px solid #e0b84a;padding:9px 12px;border-radius:4px}
</style>
<h1>#1964052「图表解析错误」：题干里的表格被拍平成一行行文本</h1>
<div class="sub">卷《第4章 数据分析（测试卷）》湘教版八下 · 原卷是 5 列表（空列 + 甲/乙/丙/丁）</div>
<div class="row">
  <div class="box b1"><pre>__B__</pre></div>
  <div class="box b2"><div class="q">__A__</div></div>
</div>
<div class="note">原卷：行名 <b>x̄/环</b> 与 <b>s²</b>；库里 <b>“平均数”</b> 整格消失只剩 <b>“/环”</b>，<b>“方差 s²”</b> 只剩一个孤零零的 <b>“2”</b>，四个运动员的列名与数值串成一行空格文本。</div>
'''
page=page.replace('__B__',html.escape(BEFORE)).replace('__A__',aft)
open(hp,'w',encoding='utf-8').write(page)
import sub_shot
