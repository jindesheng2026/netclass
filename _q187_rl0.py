# -*- coding: utf-8 -*-
import io, os
P = r"E:\jin\netclass\解析规则.md"
txt = open(P, encoding="utf-8").read()
print("原行数:", txt.count("\n") + 1)
print("尾部200:", repr(txt[-200:]))
