# -*- coding: utf-8 -*-
import sqlite3, io, sys, csv, json, re, os, collections
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
DB=r'E:\jin\netclass\data\app.db'; MEDIA=r'E:\jin\netclass\data\media'
IMG=re.compile(r'【IMG:([^】]+)】')
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\_d508w_水印总集_20261218.csv',encoding='utf-8-sig')))[1:]
wm={(r[0],r[1]) for r in rows}
c=sqlite3.connect(r'file:%s?mode=ro'%DB,uri=True); c.row_factory=sqlite3.Row
# 1) 残留复扫：全库任何题仍引用总集水印
resid=[]; fields=collections.Counter()
for q in c.execute("SELECT id,resource_id,stem,options,answer,analysis,images FROM questions"):
    rid=str(q['resource_id'])
    try: imgs=[str(x) for x in json.loads(q['images'] or '[]')]
    except Exception: imgs=[]
    flds={'stem':q['stem'] or '','options':q['options'] or '','answer':q['answer'] or '','analysis':q['analysis'] or ''}
    allfn=imgs+IMG.findall(' '.join(flds.values()))
    for fn in allfn:
        if (rid,fn) in wm:
            resid.append((q['id'],rid,fn)); fields['resid']+=1
print('残留水印引用题/段:',len(resid))
for r in resid[:20]: print('  残留',r)
# 2) 基线持平
print('questions 总数',c.execute("SELECT COUNT(*) FROM questions").fetchone()[0],'(基线 790940)')
print('golden_truth',c.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],'(基线 10)')
print('answers',c.execute("SELECT COUNT(*) FROM answers").fetchone()[0],'(基线 300)')
# 3) 留痕
log=c.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D508W'").fetchone()[0]
print('D508W 留痕条数',log,'(应 331)')
# 4) 摘除题 options JSON 合法性抽查
bad=0
for q in c.execute("SELECT id,options FROM questions WHERE options LIKE '%【IMG:%'"):
    try: json.loads(q['options'] or '[]')
    except Exception: bad+=1
print('options 非合法 JSON 题',bad)
