p = r"E:\jin\netclass\tools\_fix_g0.py"
b = open(p, "rb").read()
i = b.find(b"IMG_RE")
print(repr(b[i:i+90]))
s = b.decode("utf-8")
for ch in "【】":
    print(ch, hex(ord(ch)), "出现", s.count(ch), "次")
