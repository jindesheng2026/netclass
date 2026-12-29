# -*- coding: utf-8 -*-
"""入库守卫：IMG 文件名规范化 + 同一图只挂一个题
1) 文件名里的 p{rid}_x²_/x³_ 一律改回 x2_/x3_（上标回写脚本曾把「x2」当平方改掉）
2) 同一张图在同一卷里被多个题干的【IMG:】内联时，只保留最早出现的那题
用法：在 ingest 写库前调用 sanitize(qs, rid)
"""
import os
import re

SUPNAME = re.compile(u'(p\\d+_x)[²³](_)')
IMGREF = re.compile(u'【IMG:([^】]+)】')

# D262 IMG 断头：解析会把「【IMG:xxx.png】」的尾部吞掉，留下「【IMG:p59520_344.」这种残缺标记。
# 两档：A 扩展名还在、只缺 】→ 直接补；B 文件名被切 → 到 media/<rid>/ 按前缀找回唯一文件；
# 找不回的原样留着，交给 qa 的 Q22 只标不删。
IMG_HEAD = re.compile(u'【IMG:(p\\d+_[0-9A-Za-z_\\-]*)(?:\\.([A-Za-z]{2,4}))?')
_EXT_OK = {'.png', '.jpeg', '.jpg', '.gif', '.bmp', '.wmf', '.emf', '.tiff'}
_DIR_CACHE = {}


def _match_file(pre, media_dir):
    """按前缀在 media 目录里找回被切断的文件名；唯一命中优先 .png，多命中给第一个 png"""
    if not pre or not media_dir:
        return None
    v = _DIR_CACHE.get(media_dir)
    if v is None:
        try:
            v = sorted(os.listdir(media_dir))
        except Exception:
            v = []
        _DIR_CACHE[media_dir] = v
    hit = [x for x in v if x.startswith(pre) and x != pre]
    if not hit:
        return None
    if len(hit) == 1:
        return hit[0]
    png = [x for x in hit if x.lower().endswith('.png')]
    return png[0] if png else hit[0]


def close_heads(text, media_dir=None):
    """补齐缺 】 的 IMG 标记，返回 (新文本, 补数)。找不到文件的保持原样"""
    if not text or u'【IMG:' not in text:
        return text, 0
    out, pos, n = [], 0, 0
    for m in IMG_HEAD.finditer(text):
        if m.start() < pos:
            continue
        name, ext, end = m.group(1), m.group(2), m.end()
        nxt = text[end:end + 1]
        if nxt == u'】':
            continue
        if ext and (u'.' + ext.lower()) in _EXT_OK:
            new = u'【IMG:%s.%s】' % (name, ext)
        else:
            full = _match_file(name.rstrip(u'_'), media_dir)
            if not full:
                continue
            new = u'【IMG:%s】' % full
            if nxt == u'.':          # 「p59520_344. 10分」里那个句点属于残缺标记
                end += 1
        out.append(text[pos:m.start()])
        out.append(new)
        pos, n = end, n + 1
    out.append(text[pos:])
    return u''.join(out), n


def fix_names(text):
    def _rep(m):
        return m.group(1) + (u'2' if u'²' in m.group(0) else u'3') + m.group(2)
    return SUPNAME.sub(_rep, text or u'')


def sanitize(qs, media_dir=None):
    """qs: parser 产出的题目 list[dict]，就地修正，返回 (改名数, 去重数, 补头数)

    media_dir 给了才做「文件名被切→到磁盘找回」，否则只补「扩展名还在、只缺 】」的那种。
    """
    closed = 0
    for q in qs:
        for f in ('stem', 'options', 'answer', 'analysis'):
            v = q.get(f)
            if not v or u'【IMG:' not in v:
                continue
            nv, k = close_heads(v, media_dir)
            if k:
                closed += k
                q[f] = nv
    renamed = 0
    for q in qs:
        for f in ('stem', 'options', 'answer', 'analysis'):
            v = q.get(f)
            if not v or (u'_x²_' not in v and u'_x³_' not in v):
                continue
            nv = fix_names(v)
            if nv != v:
                renamed += 1
                q[f] = nv
    seen, dup = {}, 0
    for q in qs:
        s = q.get('stem') or u''
        for fn in IMGREF.findall(s):
            if fn in seen:
                q['stem'] = s.replace(u'【IMG:%s】' % fn, u'', 1)
                s = q['stem']
                dup += 1
            else:
                seen[fn] = True
    return renamed, dup, closed


HAN = re.compile(u'[\\u4e00-\\u9fff]')


def strip_wm(qs, media_dir=None):
    """入库前置：剔除机构水印图（4 类 md5 黑名单，判据见 imgkind._WM_MD5）。

    命中水印从 images 清单移除，并从 stem/options/answer/analysis 的 IMG 标记同步摘除。
    正文题图/公式图保留；只按 md5 命中，不按尺寸/比例判。返回被剔除水印的题数。
    """
    import imgkind
    n = 0
    for q in qs:
        imgs = list(q.get('images') or [])
        cand = set(imgs)
        for f in ('stem', 'options', 'answer', 'analysis'):
            v = q.get(f)
            if isinstance(v, list):
                for o in v:
                    cand |= set(IMGREF.findall(o or u''))
            else:
                cand |= set(IMGREF.findall(v or u''))
        wm = set()
        for fn in cand:
            if not media_dir:
                continue
            p = os.path.join(media_dir, fn)
            if imgkind._wm_hit(p):
                wm.add(fn)
        if not wm:
            continue
        keep = [x for x in imgs if x not in wm]
        if keep != imgs:
            q['images'] = keep
        for f in ('stem', 'options', 'answer', 'analysis'):
            v = q.get(f)
            if isinstance(v, list):
                q[f] = [IMGREF.sub(lambda m: u'' if m.group(1) in wm else m.group(0), o or u'') for o in v]
            elif v and wm & set(IMGREF.findall(v)):
                q[f] = IMGREF.sub(lambda m: u'' if m.group(1) in wm else m.group(0), v)
        n += 1
    return n


def flag_piles(qs):
    """公式碎片图堆：题干内联 IMG>=10 且汉字<30、去图后几乎没有文字 → 网页上不可读。
    与存量出池同一口径（_imgsmall_out.py 保守档），返回被判定的题数（同时置 pickable=0、打 flag）。"""
    out = 0
    for q in qs:
        s = q.get('stem') or u''
        ns = len(IMGREF.findall(s))
        if ns < 10:
            continue
        if len(HAN.findall(s)) >= 30:
            continue
        rest = re.sub(u'[\\s，。、；：（）()？?！!．.\\-—+*/=%$v]', u'', IMGREF.sub(u'', s))
        if len(rest) >= 40:
            continue
        q['_pile'] = ns
        out += 1
    return out
