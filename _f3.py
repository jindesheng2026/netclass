import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
def n(sql,args=()): return db.q1(sql,args)["n"]
base="pickable=1 and (stem like '%折叠%' or stem like '%纸片%' or stem like '%对折%' or stem like '%翻折%')"
print("含折叠词", n("select count(*) n from questions where "+base))
print("  其中无图标记", n("select count(*) n from questions where "+base+" and stem not like '%【IMG:%'"))
print("  其中 images 为空且无标记", n("select count(*) n from questions where "+base+" and stem not like '%【IMG:%' and (images is null or images in ('','[]'))"))
print("  初中段(7-9)", n("select count(*) n from questions q join resources r on r.id=q.resource_id where q."+base.replace("stem","q.stem").replace("images","q.images").replace("pickable","q.pickable")+" and r.stage in ('初中','七年级','八年级','九年级')"))
print("含'沿虚线'或无图", n("select count(*) n from questions where pickable=1 and stem like '%沿%虚线%' and stem not like '%【IMG:%'"))
print("含'剪'或'拼'无图", n("select count(*) n from questions where pickable=1 and (stem like '%剪成%' or stem like '%拼成%') and stem not like '%【IMG:%'"))
