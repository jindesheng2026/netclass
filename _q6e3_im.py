from PIL import Image
for fn in ("p743287_p7_1.png", "p743287_p8_3.png"):
    p = r"E:\jin\netclass\data\media\743287\%s" % fn
    im = Image.open(p)
    print(fn, im.size, im.mode)
