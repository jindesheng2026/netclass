# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
stat={'short_sym':0,'opt_empty':0,'ans_long_ana':0,'watermark':0,'dup_head':0,'stem_has_url':0,'ana_short':0}
for r in rows:
    stem=(r['stem'] or '').strip(); ans=(r['answer'] or '').strip(); ana=(r['analysis'] or '').strip(); opt=r['options'] or ''
    if len(stem)<=8 and not re.search(r'[一-龥]{4,}',stem): stat['short_sym']+=1
    if qtype:=r['qtype']:
        if r['qtype'] in ('choice','multi') and (not opt or opt in ('[]','{}','null')): stat['opt_empty']+=1
    if len(ans)>60 and not ana: stat['ans_long_ana']+=1
    if re.search(r'微信|QQ|qq群|联系电话|1[3-9]\d{9}|www\.|http|二维码|扫码',stem): stat['stem_has_url']+=1
    if 0<len(ana)<=8: stat['ana_short']+=1
print('在池',len(rows))
for k,v in stat.items(): print(k,v)
db.close()
