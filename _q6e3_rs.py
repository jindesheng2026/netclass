from PIL import Image
MED = r"E:\jin\netclass\data\media\732779"
p = MED + r"\q2084357_expr.png"
im = Image.open(p)
print("原", im.size)
w = 250
h = int(im.size[1] * w / float(im.size[0]))
im2 = im.resize((w, h), Image.LANCZOS)
im2.save(p)
print("新", im2.size, "比例 %.2f" % (w / float(h)))
