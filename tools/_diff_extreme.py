# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id, b.diff_score o, q.diff_score n, b.diff_star os_, q.diff_star ns_,
                           LENGTH(q.stem) ls, q.points p, q.images im
                    FROM _diff_bak b JOIN questions q ON q.id=b.id
                    WHERE b.diff_score IS NOT NULL
                    ORDER BY (q.diff_score-b.diff_score) ASC LIMIT 6""").fetchall()
for r in rows:
    kp = 0
    try:
        kp = len(json.loads(r["p"] or "[]"))
    except Exception:
        pass
    print("#%d %s→%.1f 星%s→%s stem长%d points=%d images=%d" %
          (r["id"], r["o"], r["n"], r["os_"], r["ns_"], r["ls"], kp, len(r["im"] or "")))
rows = c.execute("""SELECT q.id, b.diff_score o, q.diff_score n, q.points p, LENGTH(q.stem) ls
                    FROM _diff_bak b JOIN questions q ON q.id=b.id
                    WHERE b.diff_score IS NOT NULL
                    ORDER BY (q.diff_score-b.diff_score) DESC LIMIT 4""").fetchall()
for r in rows:
    print("UP #%d %s→%.1f stem长%d points=%s" % (r["id"], r["o"], r["n"], r["ls"], (r["p"] or "")[:60]))
c.close()
