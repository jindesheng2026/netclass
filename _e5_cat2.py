import sys,os,shutil,random,json; sys.path.insert(0,r"E:\jin\netclass")
import db, parser
parser.MEDIA_DIR=os.path.join(r"E:\jin\netclass","data","_audit_media")
ids=[r["id"] for r in db.qall("select id from resources where question_count>0 and parse_status in ('parsed','noanswer') and parser_ver is null and subject in ('数学','物理','化学','英语')")]
random.seed(20261215); picks=random.sample(ids,20)
cat={"库有_新无":0,"库无_新有":0,"两有不同":0,"两无":0}
st={"库长":0,"新长":0,"同长":0}
vol=[]
for rid in picks:
    r=db.q1("select * from resources where id=?",(rid,))
    try: stt,qs,msg,_=parser.parse_resource(r)
    except Exception as e:
        print("失败",rid,e); continue
    finally: shutil.rmtree(os.path.join(parser.MEDIA_DIR,str(rid)),ignore_errors=True)
    old=db.qall("select stem,answer from questions where resource_id=? order by seq",(rid,))
    struct = abs(len(qs)-len(old))>max(3,0.3*len(old))
    vol.append({"rid":rid,"name":(r["name"] or "")[:60],"grade":r["grade"],"subject":r["subject"],
                "lib":len(old),"new":len(qs),"struct":struct,"status":stt})
    if struct: continue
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
json.dump({"vol":vol,"ans":cat,"stem":st},open(r"E:\jin\netclass\data\export\reparse_vs_lib_20261215.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
n=len(vol); sm=sum(1 for v in vol if v["struct"])
print("样本 %d 卷  结构变化 %d (%.0f%%)  状态: "%(n,sm,100*sm/n), {k:sum(1 for v in vol if v["status"]==k) for k in set(v["status"] for v in vol)})
print("答案",cat); print("题干",st)
for v in vol: print("  %-8s %s %s 库%3d 新%3d %s %s"%(v["rid"],v["grade"],v["subject"],v["lib"],v["new"],"结构变化" if v["struct"] else "     ",v["name"][:30]))
