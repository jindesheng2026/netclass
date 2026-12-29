# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
DB=r"data\app.db"
c=sqlite3.connect(DB,timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r72_bak(
 id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

PLAN={
 1271974: {"drop_img":"p25037_101.png"},
 1272093: {"drop_img":"p25045_028.png"},
}
TYPE_RE=re.compile(r"类型[一二三四五六七八九十]+、")

for qid,cfg in PLAN.items():
    r=c.execute("SELECT id,stem,images FROM questions WHERE id=?",(qid,)).fetchone()
    stem=r['stem']; imgs=json.loads(r['images'] or "[]")
    lines=stem.split("\n")
    cut=next((i for i,l in enumerate(lines) if TYPE_RE.search(l)), None)
    assert cut is not None, f"{qid} 未定位到类型标题行"
    # 残文行 = 从类型标题行起；其前一行若为装饰图标行也一并剥离
    keep=lines[:cut]
    # 最后一行若是待删装饰图标 IMG，去掉
    while keep and f"【IMG:{cfg['drop_img']}】" in keep[-1]:
        keep.pop()
    new_stem="\n".join(keep).rstrip()
    new_imgs=[x for x in imgs if x!=cfg['drop_img']]
    # 备份
    c.execute("INSERT INTO _r72_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
              (qid,"stem",stem,new_stem,ts))
    c.execute("INSERT INTO _r72_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
              (qid,"images",r['images'],json.dumps(new_imgs,ensure_ascii=False),ts))
    c.execute("UPDATE questions SET stem=?,images=? WHERE id=?",
              (new_stem,json.dumps(new_imgs,ensure_ascii=False),qid))
    print("#"*20,qid,"cut@line",cut)
    print("NEW STEM:\n",new_stem)
    print("NEW IMAGES:",new_imgs)
c.commit(); c.close()
