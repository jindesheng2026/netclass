import sys,os,shutil,random; sys.path.insert(0,r"E:\jin\netclass")
import db, parser
parser.MEDIA_DIR=os.path.join(r"E:\jin\netclass","data","_audit_media")
ids=[r["id"] for r in db.qall("select id from resources where question_count>0 and parse_status in ('parsed','noanswer') and subject='数学' and grade in ('七年级','八年级','九年级') and parser_ver is null")]
random.seed(20261215); picks=random.sample(ids,10)
cat={"库有_新无":0,"库无_新有":0,"两有不同":0,"两无":0}
st={"库长":0,"新长":0,"同长":0}
for rid in picks:
    r=db.q1("select * from resources where id=?",(rid,))
    try: stt,qs,msg,_=parser.parse_resource(r)
    except Exception as e:
        print("失败",rid,e); continue
    finally: shutil.rmtree(os.path.join(parser.MEDIA_DIR,str(rid)),ignore_errors=True)
    old=db.qall("select stem,answer from questions where resource_id=? order by seq",(rid,))
    for i,q in enumerate(qs):
        if i>=len(old): break
        os_=(old[i]["stem"] or "").strip(); ns=(q.get("stem") or "").strip()
        oa=(old[i]["answer"] or "").strip(); na=(q.get("answer") or "").strip()
        if os_!=ns:
            if len(os_)>len(ns)+10: st["库长"]+=1
            elif len(ns)>len(os_)+10: st["新长"]+=1
            else: st["同长"]+=1
        if oa and not na: cat["库有_新无"]+=1
        elif na and not oa: cat["库无_新有"]+=1
        elif oa and na and oa!=na: cat["两有不同"]+=1
        else: cat["两无"]+=1
    print("卷",rid,"库",len(old),"新",len(qs),"状态",stt)
print("\n答案:",cat)
print("题干长度:",st)
