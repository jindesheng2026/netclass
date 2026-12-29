import sys, re, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,subject from resources where parse_status='pending' and subject in ('数学','物理','化学')")
DOC = {'.doc','.docx','.pdf'}
IMG = {'.jpg','.jpeg','.png','.bmp','.tif','.tiff','.webp','.gif'}
AUD = {'.mp3','.wav','.m4a','.mp4','.avi'}
n = {'图片扫描件':0,'课件PPt':0,'表格':0,'压缩包':0,'音视频':0,'答题卡':0,'讲义/奥数':0,'其他非文档':0}
keep = []
for r in rows:
    ext=(r['ext'] or '').lower(); nm=r['name'] or ''
    if ext in DOC:
        if re.search(r'答题卡|答题纸|纯答案|答案卷', nm):
            db.execute("update resources set parse_status='skipped', parse_msg='答题卡，不是试卷', internal_only=1 where id=?",(r['id'],)); n['答题卡']+=1
        elif re.search(r'讲义|奥数|专题精讲|竞赛集训|知识', nm) or '学而思' in (r['path'] or ''):
            db.execute("update resources set parse_status='skipped', parse_msg='讲义/奥数专题，不是整卷', internal_only=1 where id=?",(r['id'],)); n['讲义/奥数']+=1
        else:
            keep.append(r)
        continue
    if ext in IMG:
        db.execute("update resources set parse_status='skipped', parse_msg='图片扫描件，按严格口径不入库', internal_only=1 where id=?",(r['id'],)); n['图片扫描件']+=1
    elif ext in ('.ppt','.pptx'):
        db.execute("update resources set parse_status='skipped', parse_msg='课件PPT，不是试卷', internal_only=1 where id=?",(r['id'],)); n['课件PPt']+=1
    elif ext in ('.xls','.xlsx'):
        db.execute("update resources set parse_status='skipped', parse_msg='表格文件，不是试卷', internal_only=1 where id=?",(r['id'],)); n['表格']+=1
    elif ext in ('.zip','.rar','.7z'):
        db.execute("update resources set parse_status='skipped', parse_msg='压缩包，需解包再入库', internal_only=1 where id=?",(r['id'],)); n['压缩包']+=1
    elif ext in AUD:
        db.execute("update resources set parse_status='skipped', parse_msg='音视频，非试卷', internal_only=1 where id=?",(r['id'],)); n['音视频']+=1
    else:
        db.execute("update resources set parse_status='skipped', parse_msg='非试卷文档(%s)'%ext, internal_only=1 where id=?",(r['id'],)); n['其他非文档']+=1
print('清洗:', n)
out = 'data/待解析_数理化_剩余.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','name','path','ext','size'])
    for r in keep: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size']])
print('待解析真试卷', len(keep), '->', out)
for r in keep: print('   ', r['subject'], (r['name'] or '')[:60])
