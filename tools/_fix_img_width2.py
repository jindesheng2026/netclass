# -*- coding: utf-8 -*-
"""修正上一步：这些字符串里还带 % 格式化，100% 必须写成 100%%"""
p = r"E:\jin\netclass\app.py"
s = open(p, encoding="utf-8").read()
n = s.count("max-width:100%")
s = s.replace("max-width:100%", "max-width:100%%")
open(p, "w", encoding="utf-8").write(s)
print("replaced", n)
