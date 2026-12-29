from PIL import Image, ImageDraw, ImageFont
p=r"E:\jin\netclass\data\export\统一质检_收尾_20261214.png"
im=Image.open(p).crop((0,0,1400,1546))
d=ImageDraw.Draw(im)
f=ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc",18)
d.rectangle([0,1500,1400,1546],fill=(250,250,247))
d.text((56,1512),r"E:\jin\netclass  ·  台账：data\export\统一质检_收尾_20261214.csv",font=f,fill=(110,116,128))
p2=r"E:\jin\netclass\data\export\统一质检_收尾_20261214_final.png"
im.save(p2,optimize=True); print(p2, im.size)
