# -*- coding: utf-8 -*-
import io, re
p = r"E:\jin\netclass\tools\_wm_deep3.py"
s = io.open(p, encoding='utf-8').read()
s = s.replace("(?:公众号)?[，,、]?\\s*", "(?:公\\s*众\\s*号)?[，,、]?\\s*")
s = s.replace("关注[微]?信?公众号\\s*", "关注\\s*[微]?\\s*信?\\s*公\\s*众\\s*号\\s*")
io.open(p, 'w', encoding='utf-8').write(s)
print("patched")
