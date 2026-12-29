# -*- coding: utf-8 -*-
import sqlite3, json, re, datetime

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB, timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _q05_bak(
    id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts = datetime.datetime.now().isoformat(timespec="seconds")
QID = 1895507

r = cur.execute("SELECT options, analysis, images FROM questions WHERE id=?", (QID,)).fetchone()
old_opt, old_ana, old_img = r[0], r[1], r[2]

# 1) 选项：去掉误挂的答案块图 p46_1
arr = json.loads(old_opt)
arr[3] = re.sub(r"\s*【IMG:p734535_p46_1\.png】", "", arr[3]).strip()
new_opt = json.dumps(arr, ensure_ascii=False)

# 2) 解析：截到「故选：X．」，去掉其后下一题残文与整页块图 p47_2
m = re.search(r"故选[：:]?\s*[A-DＡ-Ｄ][．.。]?", old_ana)
new_ana = old_ana
if m:
    new_ana = old_ana[:m.end()].rstrip("．.。 ") + "．"
new_ana = re.sub(r"\s*【IMG:p734535_p47_2\.png】", "", new_ana).strip()

# 3) images：只留题干图 p46_3
old_imglist = json.loads(old_img)
new_imglist = [x for x in old_imglist if x != "p734535_p46_1.png" and x != "p734535_p47_2.png"]
new_img = json.dumps(new_imglist, ensure_ascii=False)

for field, oldv, newv in (("options", old_opt, new_opt),
                           ("analysis", old_ana, new_ana),
                           ("images", old_img, new_img)):
    cur.execute("INSERT INTO _q05_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                (QID, field, oldv, newv, ts))
cur.execute("UPDATE questions SET options=?, analysis=?, images=? WHERE id=?",
            (new_opt, new_ana, new_img, QID))
c.commit()

print("NEW OPT", new_opt)
print("NEW IMG", new_img)
print("ANA tail:", repr(new_ana[-60:]))
chk = cur.execute("SELECT options,analysis,images,answer FROM questions WHERE id=?", (QID,)).fetchone()
print("CHECK ans", chk[3], "|", chk[0], "|", chk[2])
c.close()
