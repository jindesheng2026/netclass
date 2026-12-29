from PIL import Image
p=r"E:\jin\netclass\data\media\8766\p8766_067.wmf"
im=Image.open(p)
print("原始",im.size,"info dpi",im.info.get("dpi"))
im.info["dpi"]=(288,288)
im.load()
print("288dpi 后",im.size)
im.save(r"E:\jin\netclass\data\export\_t_wmf288.png")
im2=Image.open(p); im2.info["dpi"]=(600,600); im2.load()
print("600dpi 后",im2.size)
im2.save(r"E:\jin\netclass\data\export\_t_wmf600.png")
