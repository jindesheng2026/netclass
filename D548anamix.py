# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,qtype,analysis FROM questions WHERE pickable=1").fetchall()
mix=[]
for r in rows:
    ana=r['analysis'] or ''
    n_city=len(re.findall(r'20[0-2][0-9]\s*(?:年|省|市|州|区)',ana))
    n_xuan=len(re.findall(r'故选',ana))
    if n_city>=2 or n_xuan>=3:
        mix.append((r['id'],r['resource_id'],r['qtype'],len(ana),n_city,n_xuan))
print('解析揉入同类候选:',len(mix))
byrid=collections.Counter(x[1] for x in mix)
print('rid数:',len(byrid),' top:',byrid.most_common(8))
for x in sorted(mix,key=lambda t:-t[3])[:15]: print('  #%d rid%s [%s] 长%d 城市×%d 故选×%d'%x)
db.close()
