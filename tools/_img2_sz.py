import os, sys, re, sqlite3, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (87934, 1229814, 1709193, 1243870):
    q = c.execute("SELECT stem, resource_id FROM questions WHERE id=?", (qid,)).fetchone()
    print("#%s 卷%s" % (qid, q["resource_id"]))
    for fn in re.findall(r"【IMG:([^】]+)】", q["stem"] or ""):
        try:
            pw, ph = A._img_px(q["resource_id"], fn)
        except Exception as e:
            print("   ", fn, "读尺寸失败", e); continue
        print("   %-24s %dx%d  ratio=%.2f" % (fn, pw, ph, ph / float(pw or 1)))
