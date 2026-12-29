# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
rid=735194; fn='p735194_017.png'
d=os.path.join(config.MEDIA_DIR,str(rid))
for f in os.listdir(d):
    if f.startswith('p735194_017'):
        print('file',f, os.path.getsize(os.path.join(d,f)))
pw,ph=app._img_px(rid,fn)
print('px',pw,ph,'asp',round(ph/pw,3) if pw else 0)
print('wmf_size',app._wmf_size(rid,fn))
print('wmf_is_formula',app._wmf_is_formula(rid,fn))
print('ink',app._img_ink(rid,fn))
print('color',app._img_color(rid,fn))
print('textlines',app._img_textlines(rid,fn))
print('kind',app._img_kind(rid,fn))
print('res_line_h',app._res_line_h(rid))
