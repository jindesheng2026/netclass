import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
pat=re.compile(r'14\s*[-−–]\s*4\s*6')
seen=0
for r in c.execute("select id,resource_id,seq,qtype,stem,answer,analysis,points,score,pickable,has_answer,images from questions where stem like '%14-4%' or stem like '%14−4%' or stem like '%14 - 4%'"):
    if not pat.search(r['stem'] or ''):
        continue
    seen+=1
    print("#%d 卷%d seq=%s %s %s分 pick=%s ans=%r" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['score'],r['pickable'],(r['answer'] or '')[:30]))
    print("   stem=%r" % (r['stem'] or '')[:160])
    print("   ana =%r" % (r['analysis'] or '')[:120])
    nm=c.execute("select name,path,subject,grade,parse_status from resources where id=?",(r['resource_id'],)).fetchone()
    print("   卷: %s | %s | %s %s | %s" % ((nm['name'] or '')[:50],(nm['path'] or '')[-60:],nm['subject'],nm['grade'],nm['parse_status']))
    print()
    if seen>=8: break
print("命中", seen)
