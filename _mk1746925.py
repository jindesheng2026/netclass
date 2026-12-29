# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with app.app.test_request_context('/'):
    def r(st,rid=735583): return app.render_q(st,rid,opt=False)
with db.db() as c:
    st,anl=c.execute('select stem,analysis from questions where id=1746925').fetchone()
old_st=u'（怀安县期末）已知m、n为常数，代数式2x⁴y+mx|5﹣ⁿ|y+xy化简之后为单项式，则mⁿ的值共有（）'
new_st=r(st)
old_an=u'则mn＝（﹣1）4＝1或mn＝（﹣1）6＝1．'
new_an=r(u'则mⁿ＝（﹣1）⁴＝1或mⁿ＝（﹣1）⁶＝1．')
old_an2=u'则mn＝（﹣2）1＝﹣2或mn＝（﹣2）9＝﹣512．'
new_an2=r(u'则mⁿ＝（﹣2）¹＝﹣2或mⁿ＝（﹣2）⁹＝﹣512．')
page=u'''<!doctype html><meta charset="utf-8">
<style>body{font-family:"Microsoft YaHei",sans-serif;font-size:15px;margin:0;padding:20px;background:#fff}
h3{margin:0 0 14px;font-size:16px}
.row{display:flex;gap:14px;margin-bottom:16px;align-items:flex-start}
.box{flex:1;padding:10px 12px;border-radius:6px;line-height:1.7}
.old{background:#fff1f0;border:1px solid #f5c2c0;color:#7a1a14}
.new{background:#f0f8ef;border:1px solid #bfdcc0;color:#14532d}
.tag{font-size:12px;color:#666;margin-bottom:6px}
</style>
<h3>#1746925：指数 |5﹣n| 只留下标 n，括号外的指数也丢了上标</h3>
<div class="row">
  <div class="box old"><div class="tag">改前</div>%s</div>
  <div class="box new"><div class="tag">改后</div>%s</div>
</div>
<div class="row">
  <div class="box old"><div class="tag">改前（解析）</div>%s<br>%s</div>
  <div class="box new"><div class="tag">改后（解析）</div>%s<br>%s</div>
</div>'''%(old_st,new_st,old_an,old_an2,new_an,new_an2)
open(r'E:\jin\netclass\data\export\_q1746925.html','w',encoding='utf-8').write(page)
print('html ok')
