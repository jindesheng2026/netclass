from PIL import Image
im = Image.open(r"E:\jin\netclass\data\export\_q1740362_fix.png")
w,h=im.size
# 选项A区域：约 y 0.47-0.57, x 0-0.45
c = im.crop((int(w*0.02), int(h*0.465), int(w*0.40), int(h*0.575)))
c = c.resize((c.width*4, c.height*4), Image.LANCZOS)
c.save(r"E:\jin\netclass\data\export\_q1740362_optA.png"); print(c.size)
