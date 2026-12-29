# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os
con = sqlite3.connect("file:E:/jin/netclass/data/app.db?mode=ro", uri=True)
q1 = lambda s: con.execute(s).fetchone()[0]
print("总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| active flag", q1("SELECT count(*) FROM quality_flags WHERE active=1"))

bak = [r[0] for r in con.execute("SELECT qid FROM _pool_del_bak_full")]
ph = ",".join("?" * len(bak))
left = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", bak).fetchone()[0]
print("本轮备份", len(bak), "questions 残留", left)
print("POOLDEL 留痕", q1("SELECT count(*) FROM q_review_log WHERE code='POOLDEL'"),
      "| D502IH 留痕", q1("SELECT count(*) FROM q_review_log WHERE code='D502IH'"))

EXP = r"E:/jin/netclass/data/export"
k = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_tightkeep_*.csv")))[-1], encoding="utf-8-sig")))
keep = [r["qid"] for r in k]
phk = ",".join("?" * len(keep))
alive = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({phk})", keep).fetchone()[0]
print("keep 清单", len(keep), "现存", alive, "（嵌答案76已删，应现存1465）")
print("留观察 2156541:", con.execute("SELECT pickable FROM questions WHERE id=?", ("2156541",)).fetchone())
con.close()
