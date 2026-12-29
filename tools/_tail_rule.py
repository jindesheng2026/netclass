# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
p = r"E:\jin\netclass\题库检测规则.MD"
s = io.open(p, encoding="utf-8").read()
print(len(s.splitlines()), "lines")
print(s[-900:])
