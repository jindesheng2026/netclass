from PIL import Image
p = r"E:\jin\netclass\data\media\734287\p734287_015.png"
im = Image.open(p).convert("RGB")
im = im.resize((im.width*4, im.height*4), Image.LANCZOS)
im.save(r"E:\jin\netclass\data\export\_o05_zoom015.png")
print(im.size)
