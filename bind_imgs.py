# -*- coding: utf-8 -*-
"""把补图解析得到的【IMG:…】按位置合并进「已有题目」，不动题、不动答案

用途：这类卷原本解析有答案但没图（PDF 只抽了文字）。整卷重解析会丢答案，
所以改成「只补图」：重解析拿一份带图占位的新结构，按题干相似度对齐，
把每张图插到它在原题干里该出现的位置。

用法：python bind_imgs.py 19043 [19045 ...]
"""
import os, re, sys, json, difflib, sqlite3, gzip, time
APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP)
import reparse_pdf_img as pdfimg
import parser, db as dbmod
from normalize import match_key as norm

IMG = re.compile(r'[ \t]*【IMG:([^】]+)】[ \t]*')
DB = os.path.join(APP, 'data', 'app.db')
MEDIA = os.path.join(APP, 'data', 'media')


def insert_imgs(old_stem, new_stem):
    """按 new_stem 里每张图前的锚文本，把图插进 old_stem 对应位置"""
    out = old_stem
    for m in IMG.finditer(new_stem):
        fn = m.group(1)
        if '【IMG:%s】' % fn in out:
            continue
        anchor = norm(new_stem[max(0, m.start() - 18):m.start()])[-8:]
        pos = None
        if anchor:
            for k in range(len(anchor), 2, -1):
                idx = out.find(anchor[-k:])
                if idx >= 0:
                    pos = idx + k
                    break
        if pos is None:
            pos = len(out)
        out = out[:pos] + ' 【IMG:%s】 ' % fn + out[pos:]
    return out


def run(rid):
    row = dbmod.q1("select id,name,path,subject from resources where id=?", (rid,))
    if not row:
        print('没有资源', rid); return
    media_dir = os.path.join(MEDIA, str(rid))
    lines, nimg = pdfimg.lines_with_images(row['path'], media_dir, 'g%d' % rid)
    qs = parser.try_multi_set(lines, subject=row['subject'] or '数学', unit_hint='')
    if qs is None:
        qs = parser.parse_lines(lines, unit_hint='', subject=row['subject'] or '数学')
    cand = [q for q in qs if '【IMG:' in (q.get('stem') or '')]
    print('重解析 %d 题，其中 %d 题带图；本卷图 %d 张' % (len(qs), len(cand), nimg))

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    olds = con.execute('select id,seq,stem,images from questions where resource_id=? order by seq', (rid,)).fetchall()
    ts = time.strftime('%Y%m%d_%H%M%S')
    bp = os.path.join(APP, 'data', 'backup', '补图合并_%d_%s.jsonl.gz' % (rid, ts))
    with gzip.open(bp, 'wt', encoding='utf-8') as f:
        for o in olds:
            f.write(json.dumps(dict(o), ensure_ascii=False) + '\n')

    used, done = set(), 0
    for o in olds:
        best, bi = None, -1
        for i, c in enumerate(cand):
            if i in used:
                continue
            r = difflib.SequenceMatcher(None, norm(o['stem']), norm(c['stem'])).ratio()
            if r > bi:
                best, bi = i, r
        if best is None or bi < 0.6:
            print('  #%s 第%s题 没找到对应（最高相似 %.2f）' % (o['id'], o['seq'], bi)); continue
        used.add(best)
        c = cand[best]
        new_stem = insert_imgs(o['stem'], c['stem'])
        if new_stem == o['stem']:
            continue
        imgs = re.findall(r'【IMG:([^】]+)】', new_stem)
        cond = 0 if not ('如图' in new_stem and not imgs) else 1
        con.execute('update questions set stem=?, images=?, cond_bad=?, cond_reason=NULL where id=?',
                    (new_stem, json.dumps(imgs, ensure_ascii=False), cond, o['id']))
        done += 1
        print('  #%s 第%s题 补图 %d 张（相似 %.2f）' % (o['id'], o['seq'], len(imgs), bi))
    con.commit()
    left = con.execute("select count(*) from questions where resource_id=? and stem like '%如图%' "
                       "and stem not like '%【IMG:%'", (rid,)).fetchone()[0]
    print('补图 %d 道；仍「如图无图」%d 道；备份 %s' % (done, left, bp))
    con.close()


if __name__ == '__main__':
    for rid in sys.argv[1:]:
        print('=== 资源', rid)
        run(int(rid))
