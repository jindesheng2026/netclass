import sys
sys.path.insert(0,r"E:\jin\netclass")
import app, db, json
with app.app.test_request_context("/"):
  with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in (1375824, 86219, 1763406, 1740909):
      r=c.execute("select resource_id,stem from questions where id=?",(qid,)).fetchone()
      h=str(app.render_q(r[1] or "", r[0], opt=False))
      print("#%s rid%s 280=%d" % (qid, r[0], h.count("18em,280px")))
      import re
      for m in re.finditer(r'src="/media/[^"]+"', h):
        pass
      # 打印每张图所在档
      for seg in re.findall(r'<img[^>]+>', h):
        fn=re.search(r'/media/[\d]+/([^".]*\.[a-z]+)', seg)
        print("   ", (fn.group(1) if fn else "?"), app._img_px(r[0], fn.group(1)) if fn else "", seg[-60:])
