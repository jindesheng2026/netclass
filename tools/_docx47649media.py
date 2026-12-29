import os, zipfile
from PIL import Image
import io
docx = r"E:\jin\netclass\data\_doc2pdf\d348007d1a71.docx"
with zipfile.ZipFile(docx) as z:
    names = [n for n in z.namelist() if n.startswith("word/media/")]
    print("媒体数", len(names))
    for n in sorted(names):
        data = z.read(n)
        try:
            im = Image.open(io.BytesIO(data)); sz = im.size
        except Exception:
            sz = "?"
        print("  ", n, len(data), sz)
