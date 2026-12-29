# -*- coding: utf-8 -*-
"""查两题图片：路径、像素尺寸、字节"""
import os, sqlite3, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
try:
    from PIL import Image
    has_pil = True
except Exception:
    has_pil = False
for qid in (1254155, 1260369):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        print("#%s 不存在" % qid); continue
    r = c.execute("SELECT id,name,subject,stage,grade FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("=" * 68)
    print("#%s 卷%s %s | %s/%s/%s | qtype=%s pickable=%s"
          % (qid, r["id"], r["name"][:44], r["subject"], r["stage"], r["grade"], q["qtype"], q["pickable"]))
    print("STEM:", (q["stem"] or "").replace("\n", " ⏎ ")[:300])
    print("OPTIONS:", (q["options"] or "")[:160])
    print("ANSWER:", repr(q["answer"])[:120])
    print("IMAGES 字段:", q["images"])
    imgs = []
    try:
        imgs = json.loads(q["images"] or "[]")
    except Exception:
        pass
    # 再扫题干里的【IMG:】引用
    import re
    refs = re.findall(r"【(?:IMG|FIG):([^】]+)】", (q["stem"] or "") + (q["answer"] or "") + (q["options"] or "") + (q["analysis"] or ""))
    print("题干/答案里的图引用:", refs)
    base = os.path.join("data", "media", str(r["id"]))
    for fn in set(list(imgs) + refs):
        fp = fn if os.path.isabs(fn) else os.path.join(base, fn)
        if not os.path.exists(fp):
            cand = [os.path.join(base, x) for x in os.listdir(base) if fn in x] if os.path.isdir(base) else []
            fp = cand[0] if cand else fp
        if os.path.exists(fp):
            sz = os.path.getsize(fp)
            dim = ""
            if has_pil:
                try:
                    with Image.open(fp) as im:
                        dim = "%dx%d" % im.size
                except Exception:
                    pass
            print("   图 %s  %d 字节  %s" % (os.path.basename(fp), sz, dim))
        else:
            print("   图缺失:", fn, "| base 存在:", os.path.isdir(base))
