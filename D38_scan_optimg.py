# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, csv, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
IMG=re.compile(r'【IMG:([^】]+)】')
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
guards={}
for t,col in (('golden_truth','qid'),('manual_block','qid'),('answers','question_id')):
    try: guards[t]=set(r[0] for r in con.execute('select %s from %s'%(col,t)))
    except Exception: guards[t]=set()
def guard(q): return q in guards['golden_truth'] or q in guards['manual_block'] or q in guards['answers']
rows=con.execute("select id,resource_id,qtype,options,images from questions where pickable=1 and options like '%【IMG:%'").fetchall()
print('选项含图题',len(rows))
hit=[]
for r in rows:
    q=r['id']
    if guard(q): continue
    try: opts=json.loads(r['options'] or '[]')
    except: continue
    if not isinstance(opts,list): continue
    rid=r['resource_id']
    rd=os.path.join(config.MEDIA_DIR,str(rid))
    for oi,o in enumerate(opts):
        ms=IMG.findall(o or '')
        for fn in ms:
            fp=os.path.join(rd,fn)
            sz=os.path.getsize(fp) if os.path.exists(fp) else -1
            if sz>30000:  # 解析截图量级
                txt=re.sub(IMG,'',o or '').strip()
                if txt:  # 选项文本非空才可能是误挂解析截图
                    hit.append((q,rid,r['qtype'],oi,fn,sz,len(txt),txt[:30]))
con.close()
print('选项内挂>30KB大图',len(hit))
os.makedirs(r'E:\jin\netclass\scratch\D38',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D38\D38_opt_bigimg.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qtype','opt_i','fn','bytes','opt_txt_len','opt_txt']); w.writerows(hit)
for x in hit[:20]: print(x)
