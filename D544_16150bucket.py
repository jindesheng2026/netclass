# -*- coding: utf-8 -*-
import os,sys,sqlite3,json,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows=con.execute('SELECT * FROM questions WHERE resource_id=16150 ORDER BY seq').fetchall()
QPROBE=['求','已知','若','抛物线','函数','坐标','范围','大小','解析式','表达式','顶点','平移','对称轴','开口','对称','图象','图像','经过','交于','比较']
def opt_n(o):
    try:
        v=json.loads(o) if o else []
        return sum(1 for x in v if str(x).strip() and 'IMG' not in str(x)[:8])
    except: return 0
def clean(s):
    return re.sub(r'【IMG:[^】]*】','',s or '').strip()
for r in rows:
    o=json.loads(r['options']) if r['options'] else []
    on=opt_n(r['options'])
    stem=clean(r['stem'])
    probe=any(k in stem for k in QPROBE)
    ans=clean(r['answer'])
    imgs=len(json.loads(r['images'])) if r['images'] else 0
    tag='KEEP?' if (r['qtype']=='choice' and on>=3 and r['has_answer']==1 and re.fullmatch(r'[A-D]',ans)) else ('REVIEW' if r['has_answer']==1 else 'DEL?')
    print(f"{tag:7} #{r['id']} seq{r['seq']:<3} {r['qtype']:<6} ha={r['has_answer']} opt={on} ans={ans[:18]!r} probe={probe} imgs={imgs} stem={stem[:40]!r}")
con.close()
