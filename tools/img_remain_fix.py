# -*- coding: utf-8 -*-
"""img_head_unfixed 剩余三类收口
 1) 无答案 11 条 -> 出池 answer_missing
 2) 断头标记 125 -> 用 images 字段补全 】；补不上截掉断头串；仍残 -> 出池
 3) 短题干 319 -> images 有图则把图片按序挂到题干末尾；images=0/无答案 -> 出池
用法：python tools/img_remain_fix.py [--apply]
"""
import sqlite3, re, os, json, sys, csv, datetime

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
APPLY = "--apply" in sys.argv
now = datetime.datetime.now().isoformat(timespec="seconds")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

rows = con.execute("""select q.id,q.resource_id,q.stem,q.images,q.answer,q.qtype from quality_flags f
 join questions q on q.id=f.qid where f.flag='img_head_unfixed' and f.active=1 and q.pickable=1""").fetchall()

def flat(s): return re.sub(r"\s+", "", s or "")
IMG_CLOSED = re.compile(r"【IMG:([^】]*)】")
IMG_OPEN = re.compile(r"【IMG:([^\s】]*)")

def split_imgs(images):
    try:
        return json.loads(images or "[]")
    except Exception:
        return []

plan = []  # (qid, rid, action, detail, new_stem)

for r in rows:
    qid, rid, stem, images, ans, qtype = r["id"], r["resource_id"], r["stem"] or "", r["images"], (r["answer"] or "").strip(), r["qtype"]
    imgs = split_imgs(images)
    closed = IMG_CLOSED.findall(stem)
    rest = IMG_CLOSED.sub("", stem)
    open_n = rest.count("【IMG:")  # 真正未闭合数（排除中文方括号干扰）
    L = len(flat(stem))
    if open_n == 0:  # 纯文字，或 IMG 全部闭合（中文【】干扰造成的误判）
        if not ans:
            plan.append((qid, rid, "out_noans", "题干有内容但答案为空", None))
            continue
        if L >= 15:
            if closed:
                plan.append((qid, rid, "repair", "IMG 闭合完整，中文方括号误判", stem))
            continue
        if len(imgs) == 0:
            plan.append((qid, rid, "out_shell", "短题干无图", None))
            continue
        refs = [fn for fn in imgs if os.path.exists(os.path.join(MEDIA, str(rid), fn))]
        if not refs:
            plan.append((qid, rid, "out_shell", "图文件全缺失", None)); continue
        new = stem.rstrip() + "\n" + "".join("【IMG:%s】" % fn for fn in refs)
        plan.append((qid, rid, "attach_img", "短题干补挂选项图 %d 张" % len(refs), new))
        continue
    # 真断头：open_n>0 —— 残串归属不可靠，一律出池（不截串留池）
    plan.append((qid, rid, "out_broken", "断头 IMG 标记无法可靠补全，出池", None))

from collections import Counter
c = Counter(x[2] for x in plan)
print("剩余在池 img_head_unfixed", len(rows))
for k, v in c.most_common(): print("  ", k, v)

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
fcsv = r"E:\jin\netclass\data\export\img_remain_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M")
with open(fcsv, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp); w.writerow(["qid", "rid", "action", "detail"])
    for x in plan: w.writerow([x[0], x[1], x[2], x[3]])
print("清单", fcsv)

if APPLY:
    for qid, rid, act, detail, new_stem in plan:
        if act.startswith("out_"):
            con.execute("insert into _warn_bak (qid,field,old_len,old,at) values (?,?,?,?,?)",
                        (qid, "stem", len(stem or ""), stem, now))
            con.execute("update questions set pickable=0 where id=?", (qid,))
            flag = "answer_missing" if act == "out_noans" else "relic_stem"
            con.execute("""insert into quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
              values (?,?,?,?,?,?,?,1) on conflict(qid,flag) do update set active=1,sev=1,detail=excluded.detail,
              detected_at=excluded.detected_at,source=excluded.source""",
              (qid, rid, flag, 1, "img 残留收口：" + detail, now, "img_remain_fix"))
            con.execute("update quality_flags set active=0 where qid=? and flag='img_head_unfixed'", (qid,))
        elif new_stem is not None:
            con.execute("insert into _warn_bak (qid,field,old_len,old,at) values (?,?,?,?,?)",
                        (qid, "stem", len(stem or ""), stem, now))
            con.execute("update questions set stem=? where id=?", (new_stem, qid))
            con.execute("update quality_flags set active=0 where qid=? and flag='img_head_unfixed'", (qid,))
    con.commit()
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("APPLY 完成 | 在池", q1("select sum(pickable) from questions"),
          "| 在池带flag", q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""))
con.close()