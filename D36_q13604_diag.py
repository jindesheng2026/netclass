# -*- coding: utf-8 -*-
import os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
rid=31777; fn='p31777_579.jpeg'
print('px',app._img_px(rid,fn),'size',app._img_size(rid,fn))
print('ink(seg,rowratio)',app._img_ink(rid,fn))
print('textlines',app._img_textlines(rid,fn))
print('color',app._img_color(rid,fn))
print('wmf_formula',app._wmf_is_formula(rid,fn),'wmf_size',app._wmf_size(rid,fn))
print('kind',app._img_kind(rid,fn))
s='如图①是长方形纸带，∠CFE ＝55 ° , 将纸带沿 EF 折叠成图② , 再沿 GE 折叠成图③ , 则图③中∠ DEF 的度数是 ．\n【IMG:p31777_579.jpeg】'
print('figure_hint',app._figure_hint(s))
w,h=app._img_px(rid,fn); asp=w/h
print('asp',round(asp,3))
# 复算 D613
if h and h<=350 and (h<=120 or asp>=3.0) and not app._wmf_size(rid,fn):
    sg,rk=app._img_ink(rid,fn)
    print('D613 进入: sg=%d rk=%.3f'%(sg,rk))
    if asp>=3.0 and sg>=2: print('  -> fig 宽扁多段块 760px')
    else:
        geo=(asp<3.0 and w>=150 and 50<=h<=130 and 0.95<=asp<=3.0)
        print('  geo613=',geo,' color<0.05=',app._img_color(rid,fn)<0.05)
        if not geo and app._img_color(rid,fn)<0.05:
            if asp>=3.0:
                em=max(0.85,h*0.0031) if rk>=0.8 else 2.5
            else:
                ln=max(1,min(4,app._img_textlines(rid,fn)))
                em=(0.87*ln+0.2*(ln-1)) if ln>=2 else max(0.85,h*0.0031)
            print('  -> eq em=%.2f'%min(3.2,em))
# 渲染实际结果
print('\n--- 渲染 HTML ---')
print(app.render_q(s,rid))
