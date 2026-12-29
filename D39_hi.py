# -*- coding: utf-8 -*-
import os, json
ROOT=r'E:\jin\netclass'
d=json.load(open(os.path.join(ROOT,'scratch','D39','D39_abs_layer.json'),encoding='utf-8'))
for x in d['hi']:
    print('#%s rid%s | %s || ans: %s'%(x[0],x[1],x[2],x[3]))
