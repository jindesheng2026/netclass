# -*- coding: utf-8 -*-
import zipfile, os
from PIL import Image
import io
src=r"D:\资料库\01 教学资源\初中\八年级\数学\教辅整书\专题4.2 一次函数的图象与性质（一）【十大题型】（教师版）.docx"
z=zipfile.ZipFile(src)
for n in z.namelist():
    if n.startswith("word/media/"):
        data=z.read(n)
        try:
            im=Image.open(io.BytesIO(data)); wh=im.size
        except Exception:
            wh=None
        print(os.path.basename(n), len(data), wh)
