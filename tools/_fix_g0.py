# -*- coding: utf-8 -*-
import sys, os, re, json, sqlite3, difflib, shutil, time
sys.path.insert(0, r"E:\jin\netclass")
import reparse_pdf_img as pdfimg, parser, bind_imgs

APP = r"E:\jin\netclass"
MEDIA = os.path.join(APP, "data", "media")
IMG_RE = re.compile(r'[ \t]*【IMG:([^】]+)】[ \t]*')
DRY = (len(sys.argv) > 1 and sys.argv[1] == "dry")
VOLS = [17648, 17786, 51553, 51550]

def strip_marks(s):
    return IMG_RE.sub('', s or ' ')

con = sqlite3.connect(os.path.join(APP, "data", "app.db")); con.row_factory = sqlite3.Row
for rid in VOLS:
    row = con.execute("select id,name,path,subject from resources where id=?", (rid,)).fetchone()
    md = os.path.join(MEDIA, str(rid))
    # 1) 删 0 字节文件，让重切生效
    removed = []
    if os.path.isdir(md):
        for fn in os.listdir(md):
            fp = os.path.join(md, fn)
            if os.path.isfile(fp) and os.path.getsize(fp) == 0:
                if DRY: removed.append(fn)
                else: os.remove(fp); removed.append(fn)
    print("="*74); print("卷 %s %s" % (rid, (row['name'] or '')[:44]))
    print("  清 0 字节: %d 张 %s" % (len(removed), removed[:8]))
    # 2) 若 dry 不删文件，重切会跳过，故 dry 分支先复制到临时目录跑
    work_md = md
    if DRY:
        work_md = os.path.join(APP, "data", "export", "_tmpg%d" % rid)
        if os.path.isdir(work_md): shutil.rmtree(work_md)
        os.makedirs(work_md, exist_ok=True)
        if os.path.isdir(md):
            for fn in os.listdir(md):
                if fn.endswith('.png'):
                    fp = os.path.join(md, fn)
                    if os.path.getsize(fp) > 0:
                        shutil.copy2(fp, os.path.join(work_md, fn))
    lines, nimg = pdfimg.lines_with_images(row['path'], work_md, 'g%d' % rid)
    qs = parser.try_multi_set(lines, subject=row['subject'] or '数学', unit_hint='')
    if qs is None: qs = parser.parse_lines(lines, unit_hint='', subject=row['subject'] or '数学')
    cand = [q for q in qs if '【IMG:' in (q.get('stem') or '')]
    print("  重解析 %d 题 / 带图 %d 题 / 图 %d 张" % (len(qs), len(cand), nimg))
    olds = con.execute("select id,seq,stem,images from questions where resource_id=? order by seq", (rid,)).fetchall()
    used = set()
    for o in olds:
        old_imgs = json.loads(o['images'] or '[]')
        if not any(True for f in old_imgs): pass
        best, bi = None, -1.0
        for i, c in enumerate(cand):
            if i in used: continue
            r = difflib.SequenceMatcher(None, bind_imgs.norm(o['stem']), bind_imgs.norm(c['stem'])).ratio()
            if r > bi: best, bi = i, r
        if best is None or bi < 0.55:
            continue
        c = cand[best]
        new_stem = bind_imgs.insert_imgs(strip_marks(o['stem']), c['stem'])
        new_imgs = IMG_RE.findall(new_stem)
        bad = [f for f in new_imgs if not os.path.exists(os.path.join(work_md, f)) or os.path.getsize(os.path.join(work_md, f)) == 0]
        if old_imgs == new_imgs and not bad: used.add(best); continue
        used.add(best)
        print("  #%s 第%s题 图 %s -> %s (相似%.2f)%s" % (o['id'], o['seq'], old_imgs, new_imgs, bi, ("  ✗仍有空图"+str(bad)) if bad else ""))
        if not DRY:
            con.execute("update questions set stem=?, images=?, cond_bad=? where id=?",
                        (new_stem, json.dumps(new_imgs, ensure_ascii=False),
                         0 if new_imgs else (1 if '如图' in new_stem else 0), o['id']))
if not DRY: con.commit()
con.close()
print("\n模式:", "DRY(未写库)" if DRY else "已写库")
