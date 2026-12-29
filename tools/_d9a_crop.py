import sys
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
p = r'E:\jin\netclass\data\export\d9a_13577_local.png'
im = Image.open(p)
print('原图', im.size)
W, H = im.size
for i, (y0, y1) in enumerate([(0, 1600), (1600, 3200), (H - 1600, H)]):
    im.crop((0, y0, W, y1)).save(r'E:\jin\netclass\data\export\d9a_13577_p%d.png' % (i + 1))
    print('段%d' % (i + 1), W, y1 - y0)
