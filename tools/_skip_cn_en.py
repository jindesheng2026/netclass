import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,path,name,ext from resources where parse_status='pending' and subject in ('语文','英语')")
img = 0; aud = 0; prim = 0
for r in rows:
    ext = (r['ext'] or '').lower(); nm = r['name'] or ''; p = r['path'] or ''
    if ext in ('.jpg','.jpeg','.png','.bmp','.gif','.tif','.tiff','.webp'):
        db.execute("update resources set parse_status='skipped', parse_msg='图片扫描件，按严格口径不入库', internal_only=1 where id=?", (r['id'],)); img += 1; continue
    if ext in ('.mp3','.wav','.m4a','.mp4','.avi'):
        db.execute("update resources set parse_status='skipped', parse_msg='音频/视频，非试卷', internal_only=1 where id=?", (r['id'],)); aud += 1; continue
    if re.search(r'扫描全能王|IMG_|微信图片|Screenshot|截图', nm):
        db.execute("update resources set parse_status='skipped', parse_msg='拍照/截图，按严格口径不入库', internal_only=1 where id=?", (r['id'],)); img += 1; continue
    if '小升初' in p or '小学' in p:
        db.execute("update resources set parse_status='skipped', parse_msg='小学/小升初，不属于初中卷', internal_only=1 where id=?", (r['id'],)); prim += 1
print('标 skipped：图片 %d、音频视频 %d、小学 %d' % (img, aud, prim))
left = db.q1("select count(*) n from resources where parse_status='pending' and subject in ('语文','英语')")
print('剩余文档类 pending:', left['n'])
