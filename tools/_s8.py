import sqlite3,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis,r.subject,r.stage
 from questions q join resources r on r.id=q.resource_id""").fetchall()
by=collections.Counter(); vol=collections.defaultdict(set)
for qid,rid,s,o,a,an,subj,stage in rows:
    t=(s or '')+(o or '')+(a or '')+(an or '')
    if any(0xF020<=ord(ch)<=0xF0FF for ch in t):
        by[subj]+=1; vol[subj].add(rid)
print('含 Symbol 区 PUA 的题按学科：')
for k,v in by.most_common(): print('  %s 题%d 卷%d' % (k,v,len(vol[k])))
print('合计 卷',len(set().union(*vol.values())))
