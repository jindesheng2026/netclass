import sys
try:
    from PIL import Image
    p=r"E:\jin\netclass\data\media\8766\p8766_067.wmf"
    im=Image.open(p)
    print("PIL 打开成功", im.size, im.mode, im.format)
    im.load()
    out=r"E:\jin\netclass\data\export\_t_wmf.png"
    im.save(out)
    print("已存",out)
    im2=Image.open(out); print("回读",im2.size,im2.mode)
except Exception as e:
    print("失败:",type(e).__name__,e)
