from PIL import Image
im = Image.open(r"E:\jin\netclass\data\export\_p03_page7.png")
print(im.size)
# 选项区 y 坐标按页面比例：页面高 1988，PDF 高约 842pt → 463pt 对应 y≈1090
crop = im.crop((40, 1040, 1380, 1230))
crop = crop.resize((crop.width*2, crop.height*2), Image.LANCZOS)
crop.save(r"E:\jin\netclass\data\export\_p04_opts.png")
print(crop.size)
