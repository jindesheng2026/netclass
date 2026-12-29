import sqlite3, sys, re, os, math
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image, ImageDraw
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
IMG = re.compile(r'【IMG:([^】]+)】')
q = c.execute('SELECT stem FROM questions WHERE id=13577').fetchone()
fs = IMG.findall(q['stem'])[:60]
md = r'E:\jin\netclass\data\media\31777'
COLS, H, PAD = 8, 74, 6
imgs = []
for f in fs:
    p = os.path.join(md, f)
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGB')
    w = max(1, int(im.width * H / im.height))
    imgs.append((f, im.resize((min(w, 320), H)))
              if w <= 320 else (f, im.resize((320, int(im.height * 320 / im.width))))
)
rows = math.ceil(len(imgs) / COLS)
CW = 340
W, HH = COLS * CW, rows * (H + 22)
canvas = Image.new('RGB', (W, HH), 'white')
d = ImageDraw.Draw(canvas)
for i, (f, im) in enumerate(imgs):
    r_, c_ = divmod(i, COLS)
    x, y = c_ * CW + 4, r_ * (H + 22) + 16
    canvas.paste(im, (x, y))
    d.text((x, r_ * (H + 22) + 2), '%d' % (i + 1), fill='red')
out = r'E:\jin\netclass\data\export\d9a_13577_碎片总览.png'
canvas.save(out)
print('图数 %d -> %s %dx%d' % (len(imgs), out, canvas.width, canvas.height))
# 连续图组统计
runs, cur = [], 0
for part in re.split(r'(【IMG:[^】]+】)', q['stem']):
    if part.startswith('【IMG:'):
        cur += 1
    else:
        if part.strip() and part.strip() not in ('', '.', ',', '，', '。'):
            if cur: runs.append(cur); cur = 0
        elif not part.strip():
            pass
if cur: runs.append(cur)
print('连续图组:', runs)
print('合并后图数约:', len(runs), '（原 99）')
