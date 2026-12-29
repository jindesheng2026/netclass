from PIL import Image
p=r"E:\jin\netclass\data\media\8766\p8766_067.wmf"
for dpi in (72,288,600):
    im=Image.open(p,dpi=dpi); im.load()
    print(dpi,"->",im.size)
    if dpi==288:
        im.save(r"E:\jin\netclass\data\export\_t_wmf288.png")
if False:
    pass
# 另外看 070 这类更复杂的
for fn in ("p8766_070.wmf","p8766_072.wmf"):
    im=Image.open(r"E:\jin\netclass\data\media\8766\%s"%fn,dpi=288); im.load()
    print(fn,im.size)
    im.save(r"E:\jin\netclass\data\export\_t_%s.png"%fn.replace(".wmf",""))
