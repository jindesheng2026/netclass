from PIL import Image
im = Image.open(r"E:\jin\netclass\data\export\_q1740362_fix.png")
print(im.size)
w,h = im.size
crop = im.crop((0, int(h*0.44), int(w*0.62), int(h*0.98)))
crop = crop.resize((crop.width*2, crop.height*2), Image.LANCZOS)
crop.save(r"E:\jin\netclass\data\export\_q1740362_opts.png")
print("ok", crop.size)
