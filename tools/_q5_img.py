import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
from PIL import Image
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT images FROM questions WHERE id=?", (1859701,)).fetchone()
print("images:", q["images"])
p = r"data\media\732123\p732123_p1_2.png"
im = Image.open(p)
print("尺寸", im.size, im.mode)
c.close()
