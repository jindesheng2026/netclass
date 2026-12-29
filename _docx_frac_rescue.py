# -*- coding: utf-8 -*-
u"""docx/doc 的空分式 / 空根号补救：先 WPS/Word COM 导出 PDF，再按题号裁整题块图，
stem 换成「原卷摘要 + 【FIG:】」。docx 里公式是 OLE/图片，文本层补不出来，只能出图。

用法：
  python _docx_frac_rescue.py [--apply] [--limit-vols N] [--preview N]
"""
import argparse
import collections
import difflib
import os
import re
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")
import parser as P

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
CACHE = r"E:\jin\netclass\data\cache\pdf"

RE_RAD = re.compile(u'√\\s*\\(\\s*\\)')
RE_FRAC = re.compile(u'\\(\\s*\\)\\s*/|/\\s*\\(\\s*\\)')
HAN = re.compile(u'[\u4e00-\u9fff]{4,}')
FFFD = chr(65533)


def kind(s):
    s = s or ''
    if RE_RAD.search(s):
        return '空根号'
    if RE_FRAC.search(s):
        return '空分式'
    return None


def prev(t, n=110):
    """原卷摘要：保留字母间单空格（英文题不能挤成一串），只压空白。"""
    t = re.sub(u'\u3000', ' ', t or '')
    t = re.sub(u'\\s+', ' ', t).strip(' 　．,，、；;：:')
    return t if len(t) <= n else t[:n].rstrip('＝=+＋-−×÷（(、，,') + u'……'


def overlap_ok(old_stem, new_text):
    """错题闸：汉字集合交叠 ≥50%，字母骨架相似度 ≥0.55。"""
    import difflib
    oh = set(re.findall(u'[\u4e00-\u9fff]', old_stem or ''))
    nh = set(re.findall(u'[\u4e00-\u9fff]', new_text or ''))
    if len(oh) >= 6:
        if len(oh & nh) / float(len(oh)) < 0.50:
            return False
    oa = re.sub(u'[^0-9A-Za-z]', '', old_stem or '').lower()
    na = re.sub(u'[^0-9A-Za-z]', '', new_text or '').lower()
    if len(oa) >= 8:
        if difflib.SequenceMatcher(None, oa, na).ratio() < 0.55:
            return False
    return True


def to_pdf(src, out):
    import win32com.client
    if os.path.exists(out) and os.path.getsize(out) > 10 * 1024:
        return True
    os.makedirs(os.path.dirname(out), exist_ok=True)
    w = win32com.client.Dispatch("Word.Application")
    w.Visible = False
    w.DisplayAlerts = 0
    try:
        d = w.Documents.Open(src, ReadOnly=True)
        d.SaveAs2(out, 17)
        d.Close(0)
    finally:
        try:
            w.Quit()
        except Exception:
            pass
    return os.path.exists(out) and os.path.getsize(out) > 10 * 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--limit-vols', type=int, default=0)
    ap.add_argument('--preview', type=int, default=0)
    ap.add_argument('--no-fuzzy', dest='no_fuzzy', action='store_true')
    a = ap.parse_args()

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""SELECT q.id,q.resource_id,q.seq,q.stem,q.images,r.path,r.ext
                           FROM questions q JOIN resources r ON r.id=q.resource_id
                           WHERE q.pickable=1 AND (r.ext='.docx' OR r.ext='.doc')""").fetchall()
    by_vol = collections.defaultdict(list)
    for r in rows:
        k = kind(r['stem'])
        if k:
            by_vol[r['resource_id']].append((r, k))
    vols = list(by_vol.keys())
    if a.limit_vols:
        vols = vols[:a.limit_vols]
    print(u"候选 %d 题 / %d 卷" % (sum(len(by_vol[v]) for v in vols), len(vols)))

    import pymupdf
    done, miss, nvol = [], 0, 0
    for rid in vols:
        path = by_vol[rid][0][0]['path']
        if not path or not os.path.exists(path):
            miss += len(by_vol[rid])
            continue
        pdf = os.path.join(CACHE, '%d.pdf' % rid)
        try:
            if not to_pdf(path, pdf):
                miss += len(by_vol[rid])
                continue
        except Exception as e:
            print(u"S %s 转 PDF 失败 %s" % (rid, e))
            miss += len(by_vol[rid])
            continue
        nvol += 1
        doc = pymupdf.open(pdf)
        blocks = P._pdf_blocks(doc)
        for r, k in by_vol[rid]:
            b = blocks.get(r['seq']) if blocks else None
            bt = (b.get('text') or '') if b else ''
            if b and overlap_ok(r['stem'], bt):
                pass
            elif a.no_fuzzy:
                b, bt = None, ''
            else:
                # 题号对不上时（旧切分改过 seq / PDF 题号形态不同），退到全卷块最佳匹配：
                # 必须过 overlap_ok，且比第二名明显更像才收，避免错题。
                b, bt = None, ''
                if blocks:
                    scored = []
                    for key, bb in blocks.items():
                        t = bb.get('text') or ''
                        if not overlap_ok(r['stem'], t):
                            continue
                        sk = lambda s: re.sub(u'[^0-9A-Za-z\\u4e00-\\u9fff]', '', s or '')
                        scored.append((difflib.SequenceMatcher(None, sk(r['stem']), sk(t)).ratio(), key, bb, t))
                    scored.sort(reverse=True)
                    if scored and scored[0][0] >= 0.55:
                        gap = scored[0][0] - (scored[1][0] if len(scored) > 1 else 0)
                        if gap >= 0.08:
                            _, key, b, bt = scored[0]
            if not b:
                miss += 1
                continue
            pg = doc[b['pno']]
            h = pg.rect.height - 6
            rect = pymupdf.Rect(b['x0'], max(6, b['y0'] - 2), b['x1'], min(b['y1'], h))
            if rect.height < 16 or rect.width < 60:
                miss += 1
                continue
            fn = 'rx_%d_%d.png' % (rid, r['seq'])
            out = os.path.join(MEDIA, str(rid), fn)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if not os.path.exists(out):
                pg.get_pixmap(clip=rect, dpi=220).save(out)
            ns = (prev(bt) + u' 【FIG:%s】' % fn).strip().replace(FFFD, u'□')
            done.append((r['id'], rid, r['stem'], ns, fn, r['images'] or ''))
            if a.preview and len(done) <= a.preview:
                print(u"--- q%s [%s] 卷%s" % (r['id'], k, rid))
                print(u"    旧: %s" % (r['stem'] or '')[:76].replace('\n', ' '))
                print(u"    新: %s" % ns[:90])
        doc.close()

    print(u"== 转出 %d 卷；可补救 %d 题，跳过 %d ==" % (nvol, len(done), miss))
    if not a.apply:
        print(u"（dry run）")
        return
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    conn.execute("CREATE TABLE IF NOT EXISTS _rad_frac_bak(qid INTEGER PRIMARY KEY, rid INTEGER,"
                 " old_stem TEXT, new_stem TEXT, fig TEXT, at TEXT)")
    conn.executemany("INSERT OR REPLACE INTO _rad_frac_bak VALUES(?,?,?,?,?,?)",
                     [(d[0], d[1], d[2], d[3], d[4], at) for d in done])
    for qid, rid, os_, ns, fn, imgs in done:
        conn.execute("UPDATE questions SET stem=?, images=? WHERE id=?",
                     (ns, (imgs + ',' + fn if imgs else fn), qid))
    conn.commit()
    print(u"已改 %d 题" % len(done))


if __name__ == '__main__':
    main()
