import sqlite3, json, os
from PIL import Image
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
for qid in (1650102, 1742212, 1626708):
    r = con.execute("select id,resource_id,images,substr(stem,1,80) s from questions where id=?", (qid,)).fetchone()
    imgs = json.loads(r['images']); fn = os.path.basename(imgs[0] if isinstance(imgs[0],str) else imgs[0].get('path',''))
    fp = os.path.join(r"E:\jin\netclass\data\media", str(r['resource_id']), fn)
    print("#%d %s | %s" % (qid, Image.open(fp).size, r['s']))
    import shutil
    shutil.copy2(fp, r"E:\jin\netclass\data\export\_s%d%s" % (qid, os.path.splitext(fn)[1]))
con.close()
