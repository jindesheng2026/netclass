import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,path,name,ext,subject,size from resources where parse_status='pending' and subject in ('数学','物理','化学')")
from collections import Counter
c = Counter(); paths = Counter()
img=aud=oth=0
for r in rows:
    ext=(r['ext'] or '').lower(); nm=r['name'] or ''
    if ext in ('.jpg','.jpeg','.png','.bmp','.tif','.tiff','.webp'): c['图片']+=1
    elif ext in ('.mp3','.wav','.m4a','.mp4'): c['音视频']+=1
    elif ext in ('.ppt','.pptx'): c['课件ppt']+=1
    elif ext in ('.xls','.xlsx'): c['表格']+=1
    elif ext=='.zip': c['压缩包']+=1
    else: c['文档']+=1
print('数理化 pending', len(rows), dict(c))
print('按科目:', dict(Counter(r['subject'] for r in rows)))
print('按路径前3层:')
for r in rows:
    p=r['path'] or ''; parts=p.split('\\')
    paths['\\'.join(parts[2:5])[:60]]+=1
for k,v in paths.most_common(12): print('  %4d %s' % (v,k))
