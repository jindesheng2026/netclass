# -*- coding: utf-8 -*-
import re
sep=re.compile(r'\s\|\s|\s\||\|\s')
lines=[
"当 a，b，c 中有两个正数、一个负数时，a/|a|、b/|b|、c/|c|中有两个 1、一个 −1，所以和为 1；",
"当 a，b，c 中有两个负数、一个正数时，a/|a|、b/|b|、c/|c|中有一个 1、两个 −1，所以和为 −1；",
"∴a/|a|+b/|b|+c/|c|的值为 ±3 或 ±1，故答案为：±3 或 ±1．",
]
for ln in lines:
    s=ln.strip()
    print(s.count('|'), bool(sep.search(s)), ln[:30])
