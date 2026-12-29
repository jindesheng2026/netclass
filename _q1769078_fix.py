# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('select analysis from questions where id=1769078').fetchone()[0]
    print('AH＝36 出现',r.count('AH＝36'),'| AH＝12 出现',r.count('AH＝12'))
    new=r.replace('AH＝36','AH＝12')
    c.execute('update questions set analysis=? where id=?',[new,1769078])
    c.commit()
    print('改后片段:',new[new.find('AH＝12')-40:new.find('AH＝12')+20])
