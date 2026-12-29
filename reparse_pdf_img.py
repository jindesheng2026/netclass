"""PDF 补图重解析：把 PDF 里内嵌的插图/图形按坐标插回题干，再重新解析

背景：textkit.extract_pdf 只抽文字，PDF 里的几何图、函数图完全丢了，于是
「如图，在 中， ，……」这类题在网站上没图可看（缺已知条件）。

做法：pymupdf 逐页取「文字行」和「图片框」，按 y 坐标归并，图片按位置插入
【IMG:xxx.png】占位，再用 parser.parse_lines 重新切题，写回题库。

用法：
  python reparse_pdf_img.py dry [数量] [路径关键字]
  python reparse_pdf_img.py run [数量] [路径关键字]
"""
import os
import re
import sys
import threading

import db
import ingest
import parser

MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'media')


def lines_with_images(path, media_dir, prefix, dpi=170):
    """返回 (lines, 图片数)：文字行与图片按纵向顺序混排"""
    import pymupdf
    os.makedirs(media_dir, exist_ok=True)
    doc = pymupdf.open(path)
    out = []
    nimg = 0
    for pno, page in enumerate(doc, 1):
        items = []
        d = page.get_text('dict')
        for b in d.get('blocks', []):
            if b.get('type') != 0:
                continue
            for l in b.get('lines', []):
                txt = ''.join(s['text'] for s in l.get('spans', [])).strip()
                if txt:
                    items.append((l['bbox'][1], l['bbox'][0], 't', l['bbox'], txt))
        for img in page.get_images(full=True):
            xref = img[0]
            for rect in page.get_image_rects(xref):
                r = tuple(rect)
                if rect.width < 24 or rect.height < 24:
                    continue
                # 站点水印/二维码（作业帮、100分等）：约 34pt（≈80px@170dpi）的近方形小图，不是题目配图
                if rect.width <= 42 and rect.height <= 42 and 0.85 <= rect.width / max(rect.height, 1) <= 1.18:
                    continue
                items.append((r[1], r[0], 'i', r, xref))
        items.sort(key=lambda x: (round(x[0], 1), x[1]))
        for _y, _x, kind, rect, val in items:
            if kind == 't':
                out.append(val)
                continue
            nimg += 1
            fn = '%s_p%d_%d.png' % (prefix, pno, nimg)
            fp = os.path.join(media_dir, fn)
            if not os.path.exists(fp):
                try:
                    pix = page.get_pixmap(clip=pymupdf.Rect(rect), dpi=dpi)
                    pix.save(fp)
                    if os.path.getsize(fp) == 0:
                        # 图框坐标越界（常见于双页拼版/放大坐标系）会落出 0 字节文件，
                        # 不删就会因为上面的 exists 判断被永久当成「已有图」。
                        # 编号保持占位（不回退 nimg），避免后续图号整体前移、和库里已有引用错位；
                        # 但不再写【IMG】标记，页面是「缺图」而不是「破图」。
                        os.remove(fp)
                        continue
                except Exception:
                    # save 中途失败会留下 0 字节文件，不清掉会被「已存在」判断当成好图
                    try:
                        if os.path.exists(fp) and os.path.getsize(fp) == 0:
                            os.remove(fp)
                    except Exception:
                        pass
                    nimg -= 1
                    continue
            out.append(' 【IMG:%s】 ' % fn)
        out.append('')
    return out, nimg


def _reparse(row, mode):
    rid, path, name = row['id'], row['path'], row['name']
    subject = row.get('subject') or '数学'
    if not os.path.exists(path):
        return None
    media_dir = os.path.join(MEDIA, str(rid))
    lines, nimg = lines_with_images(path, media_dir, 'g%d' % rid)
    qs = parser.try_multi_set(lines, subject=subject, unit_hint='')
    if qs is None:
        qs = parser.parse_lines(lines, unit_hint='', subject=subject)
    for i, q in enumerate(qs, 1):
        q['seq'] = i
    no_img = sum(1 for q in qs if '如图' in (q['stem'] or '') and '【IMG:' not in (q['stem'] or ''))
    return dict(rid=rid, name=name, n=len(qs), nimg=nimg, no_img=no_img,
                old=row['question_count'] or 0, qs=qs)


def main(mode='dry', limit=0, key=''):
    sql = ("SELECT r.id,r.name,r.path,r.question_count,r.answer_count,r.subject,"
           " (SELECT COUNT(*) FROM questions q WHERE q.resource_id=r.id AND COALESCE(q.cond_bad,0)=1) bad "
           "FROM resources r "
           "WHERE r.ext='.pdf' AND r.subject IN ('数学','物理','化学') "
           "AND COALESCE(r.parse_msg,'') NOT LIKE 'PDF 补图重解析%' "
           "AND EXISTS (SELECT 1 FROM questions q WHERE q.resource_id=r.id AND COALESCE(q.cond_bad,0)=1)")
    args = []
    if key:
        sql += " AND r.path LIKE ?"
        args.append('%' + key + '%')
    sql += " ORDER BY bad DESC, r.question_count DESC"
    rows = db.qall(sql, args)
    if limit:
        rows = rows[:limit]
    print('候选 %d 份（有缺图/缺条件的 PDF），本次处理 %d 份' % (len(rows) if not limit else len(rows), len(rows)), flush=True)
    done = 0
    for row in rows:
        box = {}

        def work():
            try:
                box['r'] = _reparse(row, mode)
            except Exception as e:
                box['e'] = e

        th = threading.Thread(target=work, daemon=True)
        th.start()
        th.join(240)
        if th.is_alive():
            print('  超时 %s' % row['name'][:40], flush=True)
            continue
        if 'e' in box:
            print('  失败 %s：%s' % (row['name'][:36], str(box['e'])[:60]), flush=True)
            continue
        r = box.get('r')
        if not r:
            continue
        print('  %-52s 旧 %3d → 新 %3d 题，补图 %3d 张，仍无图 %2d 题'
              % (r['name'][:52], r['old'], r['n'], r['nimg'], r['no_img']), flush=True)
        if mode == 'run' and r['n'] >= 3:
            new_ans = sum(1 for q in r['qs'] if q.get('has_answer'))
            old_ans = row.get('answer_count') or 0
            # 题量大幅减少 = 切题退步，宁可不动
            if r['old'] >= 10 and r['n'] < r['old'] * 0.8:
                print('    跳过：原 %d 题，重解析只剩 %d 题' % (r['old'], r['n']), flush=True)
                continue
            # 原来有答案的卷子，重解析后答案不能明显变少，否则不覆盖
            if old_ans and new_ans < old_ans * 0.8:
                print('    跳过：原答案 %d 条，重解析只有 %d 条' % (old_ans, new_ans), flush=True)
                continue
            status = 'parsed' if new_ans else 'noanswer'
            ingest.save_questions(r['rid'], r['qs'], status,
                                  'PDF 补图重解析：%d 题 / %d 条答案' % (r['n'], new_ans),
                                  quality=75 if new_ans else 70, difficulty=ingest._difficulty(r['name']))
            done += 1
    print('处理 %d 份' % done, flush=True)
    if mode == 'run':
        import mark_cond_bad as m
        m.main('run')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry',
         int(sys.argv[2]) if len(sys.argv) > 2 else 0,
         sys.argv[3] if len(sys.argv) > 3 else '')
