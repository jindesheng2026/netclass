# -*- coding: utf-8 -*-
import csv, os, re, sqlite3, json, collections, sys, datetime
EXP=r'E:\jin\netclass\data\export'
DB=r'E:\jin\netclass\data\app.db'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
BAD=set('ìíîïÄÅ£³�')
def opts_of(o):
    try: return json.loads(o or '[]')
    except: return []
def ans_clean(a):
    if not a or re.findall(r'【IMG:([^】]*)】',a): return False
    if any(c in BAD for c in a): return False
    if re.search(r'故选|解析|分析|详解|答案：|微信|页\s*共',a): return False
    return len(a.strip())<=20
cand=[]; stat=collections.Counter()
for r in rows:
    d=con.execute("SELECT stem,answer,options,pickable FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    if not d: continue
    st,an=d['stem'] or '',d['answer'] or ''
    sb=sum(c in BAD for c in st); reason=None
    if r['桶']=='B13': reason='B13题段错位串题讲义'
    elif r['桶']=='B20': reason='B20悬空结尾答案碎片'
    elif r['桶']=='B06' and sb>=3 and not ans_clean(an): reason='B06大括号/分式坏码结构残缺'
    elif r['桶']=='B08':
        opts=opts_of(d['options']); uniq=len(set(o.strip() for o in opts))
        if len(opts)<3 or uniq<=2: reason='B08选项塌陷碎片重复'
    if reason:
        cand.append({'qid':r['题目id'],'rid':r['资源id'],'grade':r['年级'],'bucket':r['桶'],'reason':reason,
            'ans':an[:30],'stem':st[:50],'pick':d['pickable']})
        stat[reason]+=1
print('候选总数',len(cand),'| 在池',sum(1 for c in cand if c['pick']==1))
print(dict(stat))
if '--run' not in sys.argv:
    print('\n[dry-run] 未写库。候选样例：')
    for c in cand[:6]: print(' ',c['qid'],c['bucket'],c['reason'],'|',c['stem'][:30])
    con.close(); sys.exit(0)
# ---- run ----
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
con.execute("""CREATE TABLE IF NOT EXISTS _r105_out_bak(
  id INTEGER, rid INTEGER, grade TEXT, bucket TEXT, reason TEXT,
  old_pickable INTEGER, old_txt_bad TEXT, old_txt_reason TEXT, stem TEXT, answer TEXT, ts TEXT)""")
n=0
for c in cand:
    qd=con.execute("SELECT pickable,txt_bad,txt_reason,stem,answer FROM questions WHERE id=?",(c['qid'],)).fetchone()
    if qd['pickable']!=1: continue
    con.execute("INSERT INTO _r105_out_bak VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (c['qid'],int(c['rid']),c['grade'],c['bucket'],c['reason'],qd['pickable'],
         str(qd['txt_bad']),qd['txt_reason'],qd['stem'],qd['answer'],ts))
    con.execute("UPDATE questions SET pickable=0,txt_bad=1,txt_reason=? WHERE id=?",(c['reason'],c['qid']))
    n+=1
con.commit()
print('已出池',n,'题，ts',ts)
# 复核
for lbl,sql in [('total',"SELECT count(*) FROM questions"),
                ('pickable',"SELECT count(*) FROM questions WHERE pickable=1"),
                ('opts_bad',"SELECT count(*) FROM questions WHERE opts_bad=1")]:
    print(lbl, con.execute(sql).fetchone()[0])
con.close()
