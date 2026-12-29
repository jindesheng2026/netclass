# -*- coding: utf-8 -*-
import os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
rid=735194; fn='p735194_017.png'
_pW,_pH=app._img_px(rid,fn)
asp=_pW/float(_pH)
geo=(asp<3.0 and _pW>=150 and 50<=_pH<=130 and 0.30<=asp<=1.05)
print('px',_pW,_pH,'asp',round(asp,3),'geo',geo)
print('color',app._img_color(rid,fn),'ink',app._img_ink(rid,fn),'lines',app._img_textlines(rid,fn))
print('wmf',app._wmf_size(rid,fn),'wformula',app._wmf_is_formula(rid,fn))
with app.app.test_request_context('/'):
    html=app.render_q('如图，【IMG:%s】'%fn,rid)
    print(html)
