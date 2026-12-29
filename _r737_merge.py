from PIL import Image
A=[Image.open(r"E:\jin\netclass\data\export\_r737_card%d.png"%i) for i in (1,2)]
w=max(i.width for i in A); h=sum(i.height for i in A)
out=Image.new("RGB",(w,h),(241,243,246)); y=0
for im in A: out.paste(im,(0,y)); y+=im.height
p=r"E:\jin\netclass\data\export\整卷重解析_737469_前后对照_1_20261214.png"; out.save(p); print(p,out.size)
B=Image.open(r"E:\jin\netclass\data\export\_r737_card3.png")
p2=r"E:\jin\netclass\data\export\整卷重解析_737469_前后对照_2_20261214.png"; B.save(p2); print(p2,B.size)
