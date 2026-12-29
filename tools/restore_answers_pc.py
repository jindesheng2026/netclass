import json, sqlite3, re, time
t0=time.time()
recs=[json.loads(l) for l in open('data/_reparse_pc_done.jsonl',encoding='utf-8') if l.strip()]
ids=[r['id'] for r in recs]
cur=sqlite3.connect('data/app.db',timeout=60); old=sqlite3.connect('data/app_before_reparse_pc.db',timeout=60)
cur.row_factory=sqlite3.Row; old.row_factory=sqlite3.Row
o=dict((r['id'],dict(r)) for r in old.execute("select * from resources where id in (%s)"%','.join(map(str,ids))))
n=dict((r['id'],dict(r)) for r in cur.execute("select * from resources where id in (%s)"%','.join(map(str,ids))))
def key_of(stem):
    s=re.sub(r'【IMG[^】]*】','',stem or ''); s=re.sub(r'\s+','',s)
    return s[:16] if len(s)>=16 else s
bad=[i for i in ids if o[i]['parse_status']=='parsed' and n[i]['parse_status'] in ('noanswer','failed')]
log=open('data/_restore_answers_pc.jsonl','a',encoding='utf-8')
filled=0; touched=0
for i in bad:
    oq={}
    for q in old.execute("select stem,answer,analysis from questions where resource_id=?",(i,)):
        k=key_of(q['stem'])
        if k and (q['answer'] or '').strip(): oq[k]=q
    if not oq: continue
    nrows=cur.execute("select id,stem,answer from questions where resource_id=?",(i,)).fetchall()
    c=0
    for q in nrows:
        k=key_of(q['stem'])
        src=oq.get(k)
        if src and not (q['answer'] or '').strip():
            cur.execute("update questions set answer=?,analysis=?,has_answer=1 where id=?",
                        (src['answer'],src['analysis'] or '',q['id']))
            c+=1
    if c:
        filled+=c; touched+=1
        ac=cur.execute("select count(*) from questions where resource_id=? and has_answer=1",(i,)).fetchone()[0]
        st='parsed'
        cur.execute("update resources set answer_count=?,parse_status=? where id=?",(ac,st,i))
        log.write(json.dumps({'id':i,'filled':c},ensure_ascii=False)+'\n')
cur.commit()
print("回填完成：%d 卷、%d 条答案，用时 %.1f 秒" % (touched,filled,time.time()-t0))
print("当前物理化学（独立卷）状态：")
for k,v in cur.execute("select parse_status,count(*) from resources where stage='初中' and subject in ('物理','化学') and dup_of is null group by 1 order by 2 desc"):
    print("   %-10s %5d" % (k,v))
print("总题数:", cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.stage='初中' and r.subject in ('物理','化学') and r.dup_of is null").fetchone()[0])
print("有答案题数:", cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.stage='初中' and r.subject in ('物理','化学') and r.dup_of is null and q.has_answer=1").fetchone()[0])
log.close()
