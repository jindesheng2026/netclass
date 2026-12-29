# -*- coding: utf-8 -*-
import os
d = r"E:\jin\netclass\data\media\17648"
for f in sorted(os.listdir(d)):
    p = os.path.join(d, f)
    print("%-26s %8d" % (f, os.path.getsize(p)))
