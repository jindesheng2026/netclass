from PIL import Image, ImageChops
import os
B=r"E:\jin\netclass\data\media\731756"
src=os.path.join(B,"p731756_191.png")
im=Image.open(src).convert("RGB")
bg=Image.new("RGB", im.size, (255,255,255))
bbox=ImageChops.difference(im,bg).getbbox()
print("原",im.size,"内容框",bbox)
if bbox:
    pad=6
    b=(max(0,bbox[0]-pad),max(0,bbox[1]-pad),min(im.width,bbox[2]+pad),min(im.height,bbox[3]+pad))
    t=im.crop(b)
    o=os.path.join(B,"p731756_191_trim.png"); t.save(o); print("→",o,t.size)
try:
    import win32com.client as w
    app=w.Dispatch("Word.Application"); print("Word 可用:",app.Version); app.Quit()
except Exception as e: print("Word 不可用:",type(e).__name__,e)
