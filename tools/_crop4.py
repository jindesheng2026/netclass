from PIL import Image
im = Image.open(r"E:\jin\netclass\data\export\_q1740362_v4.png")
w,h=im.size
c = im.crop((int(w*0.02), int(h*0.70), int(w*0.42), int(h*0.80)))
c = c.resize((c.width*4, c.height*4), Image.LANCZOS)
c.save(r"E:\jin\netclass\data\export\_q1740362_optA_v4.png"); print(c.size)
