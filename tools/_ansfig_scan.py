import os, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
RE = re.compile(r'(如图[：:]?|如上图[：:]?|如下图[：:]?)$')
n = 0; vols = set(); samp = []
for q in c.execute("SELECT id, resource_id, answer, images FROM questions WHERE answer IS NOT NULL AND answer<>'' AND (answer LIKE '%如图%' OR answer LIKE '%下图%' OR answer LIKE '%上图%')"):
    a = (q["answer"] or "").rstrip()
    if "【IMG" in a:
        continue
    if RE.search(a):
        n += 1; vols.add(q["resource_id"])
        if len(samp) < 6:
            samp.append((q["id"], q["resource_id"], a[-40:].replace("\n","⏎"), q["images"]))
print("答案以「如图：」结尾却没有图标记:", n, "题，", len(vols), "卷")
for s in samp:
    print("  q%d 卷%d %r imgs=%s" % s)
