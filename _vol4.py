import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[741269,731670,739538,741489]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    for rid in RIDS:
        r=c.execute('select id,name,subject,grade,path,question_count,parse_status,text_len from resources where id=?',[rid]).fetchone()
        q=c.execute("select count(*),sum(pickable),sum(case when images<>'[]' and images<>'' then 1 else 0 end),avg(length(stem)),sum(case when stem like '%√%' then 1 else 0 end) from questions where resource_id=?",[rid]).fetchone()
        print('rid=%s %s'%(rid,r[4][-70:] if r[4] else r[1]))
        print('   题%s 池%s 有图%s 均长%.0f 含√%s | text_len=%s status=%s'%(q[0],q[1],q[2],q[3] or 0,q[4],r[7],r[6]))
