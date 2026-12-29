# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 全库扫: stem/options/analysis 内引用的 IMG 不在 images 清单(悬空引用)
rows=db.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE pickable=1").fetchall()
dangling=[]
for r in rows:
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    refs=set(re.findall(r'【IMG:([^】]+)】',(r['stem'] or '')+(r['options'] or '')+(r['analysis'] or '')))
    miss=refs-imgs
    if miss:
        dangling.append((r['id'],r['resource_id'],sorted(miss)))
print('悬空 IMG 引用题数:',len(dangling))
for x in dangling[:20]: print('  #%d rid%s %s'%x)
# 检查 1916510/2185186 磁盘文件
for fn in ('p736284_p2_1.png','p736284_p1_1.png'):
    p=os.path.join(MEDIA,'736284',fn); print(fn,'存在' if os.path.exists(p) else '已删')
db.close()
