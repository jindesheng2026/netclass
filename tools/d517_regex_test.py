# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import qa

cases = ["（﹣ ，0）.", "（0，）.", "（﹣4，1）.", "BD CE", "AB CD", "1919 3782", "﹣1，0，1．"]
for a in cases:
    na = qa._nz(a)
    cm = qa._ANS_COORD_FRAG.match(na)
    coord = bool(cm and (not cm.group(1) or not cm.group(2)))
    an_raw = qa._NZ_TAIL.sub("", a.strip())
    ratio = bool(qa._ANS_RATIO_FRAG.match(an_raw))
    print("%-16s na=%-10s coord=%s ratio=%s" % (repr(a), repr(na), coord, ratio))
