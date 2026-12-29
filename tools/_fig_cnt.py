import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
IMG = re.compile(r"【IMG:[^】]*】")
W = re.compile(r"如图|如下图|见下图|如图所示|下图所示|见图")
n=0; vs=set(); rows=[]
for q in c.execute("SELECT id, resource_id, seq, stem, answer FROM questions WHERE stem LIKE '%如图%' OR stem LIKE '%下图%' OR answer LIKE '%如图%' OR answer LIKE '%下图%'"):
    b=(q["stem"] or "")+(q["answer"] or "")
    if IMG.search(b): continue
    if not W.search(b): continue
    n+=1; vs.add(q["resource_id"]); rows.append(q["id"])
print("题干+答案提到图且无任何图标记：%d 题 / %d 卷" % (n, len(vs)))
