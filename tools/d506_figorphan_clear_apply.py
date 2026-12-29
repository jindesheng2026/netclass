# -*- coding: utf-8 -*-
"""d506 fig_orphan 脱节旧标清标（A 图在用且落地 + E0 纯文字误挂）。
备份 _gate_flag_bak + CSV，q_review_log FLAGCLR 留痕，物理移除脱节行。
留档：B 真缺图 / C 冗余登记 / D 登记脏 / E1 含图字潜在缺图。用法 --dry|--apply"""
import sqlite3, sys, os, time, csv, json

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
OUT = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

def load(tag):
    rows = list(csv.reader(open(os.path.join(OUT, f"d506_figorphan_{tag}.csv"), encoding="utf-8-sig")))[1:]
    return [r[0] for r in rows]

target = sorted(set(load("A") + load("E0")))
print("清标候选:", len(target))

# 复核：图维度仍满足才清（A: refs/reg 落地；E0: 双空纯文字）
IMG_RE = __import__("re").compile(r"【IMG:([^】]+)】")
MEDIA = os.path.join(ROOT, "data", "media")
clear, keep = [], []
for i in range(0, len(target), 900):
    b = target[i:i+900]; ph = ",".join("?"*len(b))
    for r in con.execute(f"SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE id IN ({ph})", b):
        qid, rid, st, op, an, imgs = r
        refs = IMG_RE.findall((st or "") + (op or "") + (an or ""))
        try: reg = json.loads(imgs or "[]")
        except Exception: reg = []
        ref_miss = [f for f in refs if not os.path.exists(os.path.join(MEDIA, str(rid), f))]
        reg_miss = [f for f in reg if not os.path.exists(os.path.join(MEDIA, str(rid), f))]
        if refs and not ref_miss and not reg_miss:
            clear.append((qid, rid, "A"))          # 图在用落地
        elif not refs and not reg:
            clear.append((qid, rid, "E0"))         # 双空纯文字
        else:
            keep.append((qid, rid))
print("复核后清标:", len(clear), "| 转留档:", len(keep))

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _gate_flag_bak(qid INTEGER,flag TEXT,at TEXT,PRIMARY KEY(qid,flag))""")
with open(os.path.join(OUT, "d506_figorphan_clear_bak.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["qid", "rid", "grp", "at"]); w.writerows([(q, r, g, now) for q, r, g in clear])

for q, rid, g in clear:
    con.execute("INSERT OR REPLACE INTO _gate_flag_bak VALUES(?,?,?)", (q, "fig_orphan", now))
    con.execute("DELETE FROM quality_flags WHERE qid=? AND flag='fig_orphan'", (q,))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                    VALUES(?,?,?,?,?,?,?)""", (q, rid, "FLAGCLR", "fig_orphan_clear",
                    f"fig_orphan 脱节旧标清标/{g}", 2, now))
con.commit()
left = con.execute("SELECT count(*) FROM quality_flags WHERE flag='fig_orphan'").fetchone()[0]
print("清标后 fig_orphan 残留:", left)
con.close()
