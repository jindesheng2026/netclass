# -*- coding: utf-8 -*-
"""清理 options / answer / analysis 里指向不存在或 0 字节图片的【IMG:】标记

用法: python _optimg_clean.py dry|run
口径与应用 app._media_resolve 一致（含文件名数字前缀回退到姊妹卷目录）。
只删坏标记，不动好图；不改 stem、不改 images 数组。
"""
import os, re, sys, csv, json, time, shutil, sqlite3

APP = r"E:\jin\netclass"
MEDIA = os.path.join(APP, "data", "media")
BAK = os.path.join(APP, "data", "backup")
IMG = re.compile(r'【IMG:([^】]+)】')
PFX = re.compile(r'^(?:p|g|fix_)(\d{1,7})_')
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()


def resolve(rid, fn):
    base_fn = os.path.basename(fn)
    cands = [str(rid)]
    m = PFX.match(base_fn)
    if m and m.group(1) != str(rid):
        cands.append(m.group(1))
    for r in cands:
        for name in (fn, base_fn):
            p = os.path.join(MEDIA, r, name)
            if os.path.isfile(p):
                return p
    return None


def bad(fn, rid):
    p = resolve(rid, fn)
    return p is None or os.path.getsize(p) == 0


con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
con.row_factory = sqlite3.Row
todo = []
for row in con.execute("select id, resource_id, options, answer, analysis from questions "
                       "where options like '%【IMG:%' or answer like '%【IMG:%' "
                       "or analysis like '%【IMG:%'"):
    rid = row['resource_id']
    upd, removed = {}, 0
    for field in ('options', 'answer', 'analysis'):
        txt = row[field]
        if not txt or '【IMG:' not in txt:
            continue
        hits = [fn for fn in IMG.findall(txt) if bad(fn, rid)]
        if not hits:
            continue
        new = txt
        for fn in hits:
            new = new.replace('【IMG:%s】' % fn, '')
        new = re.sub(r'[ \t]{2,}', ' ', new)
        if field == 'options':
            try:
                arr = json.loads(new)
                arr = [re.sub(r'[ \t]{2,}', ' ', s).strip() for s in arr]
                new = json.dumps(arr, ensure_ascii=False)
            except Exception:
                pass
        upd[field] = new
        removed += len(hits)
    if upd:
        todo.append((row['id'], rid, upd, removed,
                     {k: row[k] for k in upd}))

print("待清理 %d 题 / %d 条坏标记" % (len(todo), sum(t[3] for t in todo)))
for qid, rid, upd, n, old in todo[:12]:
    print("   #%s 卷%s 删%d %s" % (qid, rid, n, list(upd)))

if MODE == 'dry':
    print("\n[dry] 未写库")
    raise SystemExit

stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(BAK, "_optimg_clean_%s.jsonl" % stamp)
with open(bak, 'w', encoding='utf-8') as f:
    for qid, rid, upd, n, old in todo:
        f.write(json.dumps({'id': qid, 'rid': rid, 'fields': old}, ensure_ascii=False) + '\n')
print("备份 ->", bak)

for qid, rid, upd, n, old in todo:
    sets = ', '.join('%s=?' % k for k in upd)
    con.execute("update questions set %s where id=?" % sets,
                list(upd.values()) + [qid])
con.commit()
print("已写库 %d 题" % len(todo))
con.close()
