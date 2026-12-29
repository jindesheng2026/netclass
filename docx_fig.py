# -*- coding: utf-8 -*-
"""从原 docx（.doc 先转 docx）按文档顺序找图，绑到缺图的题上

  python docx_fig.py <rid>          # 只看
  python docx_fig.py <rid> --run    # 写图 + 写库

思路：docx 里图片是按段落顺序排的。把 document.xml 拆成「段落 → 文字 + 图片」序列，
用题干前几个字找到该题所在段，再取到下一题之前的全部图片，按顺序绑回。
比按 PDF 坐标裁更准，专治「题干被公式吞掉、PDF 里定位不到」那批。
"""
import os, re, sys, json, shutil, sqlite3, zipfile, posixpath
import xml.etree.ElementTree as ET
from normalize import match_key as norm

APP = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(APP, 'data', 'app.db')
MEDIA = os.path.join(APP, 'data', 'media')
CONV = os.path.join(APP, 'data', 'tmp_wmf', 'conv')
NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'v': 'urn:schemas-microsoft-com:vml',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
}
RID_ATTR = '{%s}embed' % NS['a']
RID_ID = '{%s}id' % NS['r']
PUNCT = re.compile(r'[\s\u3000，。、；：？！“”‘’（）()《》【】\[\]…—·,.;:?!"\'`~/\\+=*^%$#@<>＝＋－×÷∠△⊥∥°①②③④⑤⑥⑦⑧⑨⑩【IMG:】-]')


def to_docx(path, rid):
    """把 .doc 另存成 .docx，返回 docx 路径"""
    if path.lower().endswith('.docx'):
        return path
    os.makedirs(CONV, exist_ok=True)
    out = os.path.join(CONV, 'd%d.docx' % rid)
    if os.path.exists(out) and os.path.getsize(out) > 1024:
        return out
    import win32com.client as win32
    app = win32.DispatchEx('Word.Application')
    app.Visible = False
    app.DisplayAlerts = 0
    try:
        doc = app.Documents.Open(os.path.abspath(path), ReadOnly=True, AddToRecentFiles=False)
        doc.SaveAs2(out, 16)          # 16 = wdFormatXMLDocument
        doc.Close(False)
    finally:
        try:
            app.Quit()
        except Exception:
            pass
    if not os.path.exists(out):
        raise RuntimeError('转 docx 失败')
    return out


def paragraphs(docx_path):
    """[(文字, [media 相对路径...])]"""
    z = zipfile.ZipFile(docx_path)
    rels = {}
    try:
        root = ET.fromstring(z.read('word/_rels/document.xml.rels'))
        for rel in root:
            rels[rel.get('Id')] = rel.get('Target')
    except KeyError:
        return []
    doc = ET.fromstring(z.read('word/document.xml'))
    out = []
    for p in doc.iter('{%s}p' % NS['w']):
        text = ''.join(t.text or '' for t in p.iter('{%s}t' % NS['w']))
        imgs = []
        for el in p.iter():
            rid = el.get(RID_ATTR) or el.get(RID_ID)
            if not rid or rid not in rels:
                continue
            tgt = rels[rid]
            if 'media/' in tgt.lower():
                imgs.append(posixpath.normpath(posixpath.join('word', tgt)))
        out.append((text, imgs))
    return out


def run(rid, do_write):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    res = con.execute('select id, path, ext, name from resources where id=?', (rid,)).fetchone()
    if not res:
        return 0, 0
    qs = [dict(x) for x in con.execute("""select id, seq, stem, images from questions where resource_id=?
        and stem like '%如图%' and coalesce(images,'') in ('','[]') and stem not like '%【IMG:%'
        order by seq""", (rid,)).fetchall()]
    if not qs:
        con.close()
        return 0, 0
    docx_path = to_docx(res['path'], rid)
    paras = paragraphs(docx_path)
    print('rid %d %s 段落 %d 缺图 %d 道' % (rid, res['ext'], len(paras), len(qs)))
    # 每段的规范化文字 + 图片
    pn = [norm(t) for t, _ in paras]
    # 全部题的锚点（含不缺图的），用来切区间
    all_q = [dict(x) for x in con.execute('select id, seq, stem from questions where resource_id=? order by seq', (rid,)).fetchall()]
    pos = {}
    last = -1
    for q in all_q:
        key = norm(re.sub(r'【IMG:[^】]*】', '', q['stem']))
        if len(key) < 5:
            continue
        head = key[:12]
        for i in range(last + 1, len(pn)):
            if head[:8] in pn[i]:
                pos[q['id']] = i
                last = i
                break
    z = zipfile.ZipFile(docx_path)
    outdir = os.path.join(MEDIA, str(rid))
    os.makedirs(outdir, exist_ok=True)
    ok = skip = 0
    for q in qs:
        i = pos.get(q['id'])
        if i is None:
            print('  #%d 文档里找不到这段' % q['id'])
            skip += 1
            continue
        nxt = [k for k in pos.values() if k > i]
        j = min(nxt) if nxt else len(paras)
        pool = []
        for k in range(i, min(j, i + 12)):
            pool += paras[k][1]
        if not pool:
            print('  #%d 这一段没有嵌入图片' % q['id'])
            skip += 1
            continue
        made = []
        for idx, m in enumerate(pool[:4]):
            ext = os.path.splitext(m)[1].lower()
            if ext not in ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.emf', '.wmf'):
                continue
            nm = 'd%d_q%s_%d%s' % (rid, q['seq'], idx + 1, ext)
            dst = os.path.join(outdir, nm)
            with z.open(m) as src, open(dst, 'wb') as f:
                shutil.copyfileobj(src, f)
            made.append(nm)
        if not made:
            print('  #%d 图格式不支持（%s）' % (q['id'], ','.join(os.path.splitext(x)[1] for x in pool[:3])))
            skip += 1
            continue
        print('  #%d 绑图 %d 张 → %s' % (q['id'], len(made), ', '.join(made)))
        if do_write:
            imgs = json.loads(q['images'] or '[]')
            stem = q['stem']
            for nm in made:
                if nm not in imgs:
                    imgs.append(nm)
                stem = stem.rstrip() + ' 【IMG:%s】' % nm
            con.execute('update questions set images=?, stem=?, cond_bad=0, cond_reason=NULL where id=?',
                        (json.dumps(imgs, ensure_ascii=False), stem, q['id']))
        ok += 1
    if do_write:
        con.commit()
    con.close()
    print('  成功 %d，跳过 %d' % (ok, skip))
    return ok, skip


if __name__ == '__main__':
    run(int(sys.argv[1]), '--run' in sys.argv)
