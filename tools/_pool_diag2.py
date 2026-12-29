import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
q = lambda s: c.execute(s).fetchone()[0]
print("题目总数", q("select count(*) from questions"))
print("卷总数", q("select count(*) from resources"))
print("pickable=1", q("select count(*) from questions where pickable=1"))
print("内部/重复卷题", q("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and COALESCE(r.internal_only,0)<>0"))
print("dup卷题", q("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and COALESCE(trim(r.dup_of),'')<>''"))
print("高中题", q("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and COALESCE(trim(r.stage),'') not in ('小学','初中')"))
print("pool_block卷数", q("select count(distinct rid) from pool_block where COALESCE(active,1)=1"))
print("pool_block题", q("select count(*) from questions q join pool_block pb on pb.rid=q.resource_id where q.pickable=1 and COALESCE(pb.active,1)=1"))
