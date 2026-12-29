# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app
rid=16645
for n in ('p16645_062.png','p16645_063.png','p16645_064.png','p16645_065.png','p16645_066.png','p16645_067.png','p16645_068.png'):
    try:
        print(n,'px',app._img_px(rid,n),'size',app._img_size(rid,n),'kind',app._img_kind(rid,n),'formula',app._wmf_is_formula(rid,n),'ink',app._img_ink(rid,n))
    except Exception as e: print(n,'err',e)
print('--- _wmf_is_formula 源码 ---')
import inspect
print(inspect.getsource(app._wmf_is_formula))
print('--- _figure_hint ---')
print(inspect.getsource(app._figure_hint))
