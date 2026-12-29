import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, parser, textkit
rid=int(sys.argv[1]) if len(sys.argv)>1 else 11519
r=db.q1("select id,name,path,grade,subject from resources where id=?",(rid,))
lines,_=textkit.extract_text_lines(r["path"],media_dir=None,prefix="p%d"%rid)
qs=parser.parse_lines(parser.clean_lines(lines),unit_hint=r["grade"],subject=r["subject"],keep_num=True)
old=db.qall("select seq,stem,answer from questions where resource_id=? order by seq",(rid,))
print("库",len(old),"新",len(qs),"卷",(r["name"] or "")[:40])
n=0
for i,q in enumerate(qs):
    if i>=len(old): break
    o=old[i]
    ns=(q["stem"] or "").strip(); os_=(o["stem"] or "").strip()
    na=(q["answer"] or "").strip(); oa=(o["answer"] or "").strip()
    if ns==os_ and na==oa: continue
    n+=1
    if n>3: break
    print("\n=== 第%d题"%i)
    print("旧 stem:",repr(os_[:220]))
    print("新 stem:",repr(ns[:220]))
    print("旧 ans :",repr(oa[:160]))
    print("新 ans :",repr(na[:160]))
