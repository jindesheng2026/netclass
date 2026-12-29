from PIL import Image
p=r"E:\jin\netclass\data\media\8766\p8766_067.wmf"
im=Image.open(p); im.load()
big=im.resize((im.width*8,im.height*8),Image.LANCZOS)
big.save(r"E:\jin\netclass\data\export\_t_wmf8x.png")
print(big.size)
# 再看 072（解得 n=10 那条）
for fn in ("p8766_070.wmf","p8766_072.wmf","p8766_071.wmf"):
    i2=Image.open(r"E:\jin\netclass\data\media\8766\%s"%fn); i2.load()
    b2=i2.resize((i2.width*6,i2.height*6),Image.LANCZOS)
    b2.save(r"E:\jin\netclass\data\export\_t_%s.png"%fn.replace(".wmf",""))
    print(fn,i2.size,"->",b2.size)
