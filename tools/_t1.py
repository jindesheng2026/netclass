# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import bind_imgs
old = "甲 乙 丙 丁"
new = "甲 【IMG:a.png】 乙 【IMG:b.png】 丙 【IMG:c.png】 丁"
out = bind_imgs.insert_imgs(old, new)
print("RESULT:", repr(out))
print("findall:", re.findall(r'【IMG:([^】]+)】', out))
print("bind_imgs.IMG pattern:", bind_imgs.IMG.pattern)
