# -*- coding: utf-8 -*-
import os

d = r"E:\jin\netclass\data\flag_formula"
files = os.listdir(d)
one = []
for f in files:
    try:
        with open(os.path.join(d, f), 'r', encoding='utf-8') as h:
            if h.read(1) == '1':
                one.append(f)
    except Exception:
        pass
print('flag_formula 总数', len(files), '其中为1', len(one), '为0', len(files) - len(one))
print('样例', one[:5])
