# -*- coding: utf-8 -*-
import sqlite3, os, time
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
QID = 1196197
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")

bak = con.execute("SELECT id,stem,answer FROM _d513_bak WHERE id=?", (QID,)).fetchone()
print("备份旧题干:", repr(bak["stem"][:70]))
print("备份旧答案:", repr(bak["answer"]))

# 恢复旧题干（answer 本轮未改，保持现库碎片原样）
con.execute("UPDATE questions SET stem=? WHERE id=?", (bak["stem"], QID))
# 备份表移除该条，避免重复回滚
con.execute("DELETE FROM _d513_bak WHERE id=?", (QID,))
# flag：sev0 修复标改 sev2 留档（答案错位碎片 + 题干悬空，死路）
con.execute("""UPDATE quality_flags SET sev=2, detail='D516 答案错位碎片+题干悬空，死路留档', active=1
                WHERE qid=? AND source='d516'""", (QID,))
con.commit()

cur = con.execute("SELECT stem,answer,pickable FROM questions WHERE id=?", (QID,)).fetchone()
print("回滚后题干:", repr(cur["stem"][:70]))
print("回滚后答案:", repr(cur["answer"]))
print("pickable:", cur["pickable"])
for f in con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?", (QID,)):
    print("flag:", f["flag"], "sev", f["sev"], "active", f["active"])
con.close()
