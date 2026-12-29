from PIL import Image
p=r"E:\jin\netclass\data\export\统一质检_全库总览_20261214.png"
im=Image.open(p).convert("RGB"); w,h=im.size; bg=im.getpixel((5,h-5)); y=h-1
while y>0:
    row=[im.getpixel((x,y)) for x in range(0,w,40)]
    if any(abs(c[0]-bg[0])+abs(c[1]-bg[1])+abs(c[2]-bg[2])>12 for c in row): break
    y-=1
if y<h-20: im.crop((0,0,w,y+14)).save(p)
print(Image.open(p).size)
