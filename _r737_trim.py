from PIL import Image
for i in (1,2,3):
    p=r"E:\jin\netclass\data\export\_r737_card%d.png"%i
    im=Image.open(p).convert("RGB")
    w,h=im.size
    bg=im.getpixel((5,h-5))
    y=h-1
    while y>0:
        row=[im.getpixel((x,y)) for x in range(0,w,40)]
        if any(abs(c[0]-bg[0])+abs(c[1]-bg[1])+abs(c[2]-bg[2])>12 for c in row): break
        y-=1
    if y<h-30:
        im.crop((0,0,w,y+16)).save(p)
    print(p, im.size, "->", Image.open(p).size)
