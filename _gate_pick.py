import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
for r in db.qall("select id,name,path,parse_status,question_count from resources where parse_status!='ok' and question_count=0 and size<400000 order by size limit 6"):
    print(r["id"], r["parse_status"], r["size"] if "size" in r else "", (r["path"] or "")[-50:])
print("---候选：小且全出池")
for r in db.qall("select resource_id,count(*) n,sum(pickable) p from questions group by resource_id having n<=2 and p=0 order by n desc limit 4"):
    print(r)
