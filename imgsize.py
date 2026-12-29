# -*- coding: utf-8 -*-
"""读取原卷里每张图的“真实排版尺寸”（docx 里 wp:extent），让网页和 Word 导出跟原卷一致"""

import hashlib
import os
import re
import zipfile

import config
import db
import textkit

_CACHE = {}
_RE_EXTENT = re.compile(r'<wp:extent[^>]*cx="(\d+)"[^>]*cy="(\d+)"')
_RE_EMBED = re.compile(r'r:embed="(rId\d+)"')
_RE_REL = re.compile(r'<Relationship[^>]*Id="(rId\d+)"[^>]*Target="([^"]+)"')
EMU_CM = 360000.0


def _docx_of(rid):
    r = db.q1('SELECT path FROM resources WHERE id=?', (rid,))
    if not r:
        return None
    p = r['path']
    ext = os.path.splitext(p)[1].lower()
    if ext == '.docx':
        return p
    # .doc 原本要调 Word（textkit.convert_doc）转 docx 才能读出图尺寸。
    # 但这里是多线程的 Web 服务：几个买家同时出卷时会同时 DispatchEx 起 Word，
    # combase.dll 直接 0xc0000005 把整个站点带走（已实测复现两次）。
    # 拿不到原尺寸就用启发式缩放，宁可尺寸略差，不能让站点挂。
    return None


def _sizes(rid):
    """{md5(图片字节): (宽cm, 高cm)}"""
    if rid in _CACHE:
        return _CACHE[rid]
    out = {}
    path = _docx_of(rid)
    if path and os.path.exists(path):
        try:
            with zipfile.ZipFile(path) as z:
                xml = z.read('word/document.xml').decode('utf-8', 'ignore')
                rels = z.read('word/_rels/document.xml.rels').decode('utf-8', 'ignore')
                targets = {}
                for m in _RE_REL.finditer(rels):
                    targets[m.group(1)] = m.group(2).replace('\\', '/')
                sizes_by_name = {}
                for block in re.split(r'<w:drawing', xml)[1:]:
                    me = _RE_EMBED.search(block)
                    mx = _RE_EXTENT.search(block)
                    if not (me and mx):
                        continue
                    tgt = targets.get(me.group(1))
                    if not tgt:
                        continue
                    sizes_by_name[tgt] = (int(mx.group(1)) / EMU_CM, int(mx.group(2)) / EMU_CM)
                for name, tgt in targets.items():
                    sz = sizes_by_name.get(tgt)
                    if not sz:
                        continue
                    member = 'word/' + tgt.lstrip('/')
                    try:
                        data = z.read(member)
                    except Exception:
                        continue
                    out[hashlib.md5(data).hexdigest()] = sz
        except Exception:
            out = {}
    _CACHE[rid] = out
    return out


def size_of(rid, fn):
    """某道题里某张图的原始尺寸(cm)，取不到返回 None"""
    d = _sizes(rid)
    if not d:
        return None
    for name in (fn, (os.path.splitext(fn)[0] + '.png'), (os.path.splitext(fn)[0] + '.jpeg')):
        p = os.path.join(config.MEDIA_DIR, str(rid), name)
        if not os.path.exists(p):
            continue
        try:
            h = hashlib.md5(open(p, 'rb').read()).hexdigest()
        except Exception:
            continue
        if h in d:
            return d[h]
    return None
