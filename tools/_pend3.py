import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,path,name,ext,subject from resources where parse_status='pending' and subject in ('语文','英语')")
from collections import Counter
c = Counter(); doc_school = Counter()
for r in rows:
    ext = (r['ext'] or '').lower()
    p = r['path'] or ''; nm = r['name'] or ''
    if ext in ('.jpg','.jpeg','.png','.bmp','.gif','.tif','.tiff','.webp'):
        c['图片扫描'] += 1; continue
    if ext in ('.mp3','.wav','.m4a','.mp4','.avi'):
        c['音频视频'] += 1; continue
    if re.search(r'扫描全能王|IMG_|微信图片|Screenshot|截图', nm):
        c['拍照/截图'] += 1; continue
    if '小升初' in p or '小学' in p:
        c['小学/小升初'] += 1; continue
    if re.search(r'听力', nm):
        c['听力材料'] += 1; continue
    c['其它文档'] += 1
    if '初中' in p: doc_school['初中'] += 1
    elif '中考' in p: doc_school['中考'] += 1
    else: doc_school['其他路径'] += 1
print('语文+英语 pending 构成:')
for k, v in c.most_common(): print('  %-10s %d' % (k, v))
print('其中「其它文档」路径分布:', dict(doc_school))
