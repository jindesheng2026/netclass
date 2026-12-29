# -*- coding: utf-8 -*-
import sqlite3, json, re, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
NON = "('" + "','".join(['语文','英语','道法','生物','历史','地理','科学','']) + "')"
COND = pick_rules.cond('q','r.subject')
base = """coalesce(r.subject,'') in %s and q.pickable=0 and coalesce(trim(r.subject),'')<>''
 and coalesce(trim(r.dup_of),'')='' and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
 and coalesce(trim(r.stage),'') in ('小学','初中')
 and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""" % NON
W = "from _lag_bak q join resources r on r.id=q.resource_id where " + base + " and (" + COND + ")"
RE_OPT = re.compile(r'^\s*(?:A\s*[.．、]|[A-D]\s*[.．、]\s*\S)')
RE_ANA = re.compile(r'(考点[:：]|故选|【解析】|解析[:：])')
RE_FIG = re.compile(r'(下图|如图|上图|图中|见图|图\s*[0-9１-９]|图片|下列图|图片中)')
clean=[]
for r in con.execute("select q.id,r.subject,q.stem,q.options,q.answer,q.images "+W):
    st=(r['stem'] or '').strip(); ans=(r['answer'] or '').strip()
    if RE_OPT.match(st) or RE_ANA.search(st[:80]) or len(st)<8 or not ans: continue
    try: o=json.loads(r['options'] or '[]')
    except: o=[]
    if any(len(str(x))>40 for x in o) or len(o) not in (3,4,5): continue
    if re.search(r'(M:\s|W:\s|朗读|Text\s*\d|听力)', st) and len(st)<40: continue
    clean.append(r)
print("干净集 %d 题" % len(clean))
needfig=[r for r in clean if RE_FIG.search(r['stem'] or '') and (not r['images'] or r['images']=='[]')]
print("其中题干提图但无图引用：%d 题" % len(needfig))
for r in needfig[:6]:
    print("   #%s" % r['id'], re.sub(r'\s+',' ',r['stem'])[:70])
print("\n扣掉缺图后：%d 题" % (len(clean)-len(needfig)))
from collections import Counter
c=Counter(r['subject'] for r in clean if r not in needfig)
for k,v in c.most_common(): print("   %-6s %5d" % (k,v))
con.close()
