# -*- coding: utf-8 -*-
"""g 前缀 0 字节图修复：整卷重切 + 按锚文本重绑定（不动题、不动答案）

用法：python tools\_fix_g0_v2.py dry|run [卷id...]
"""
import sys, os, re, json, sqlite3, difflib, shutil, time

APP = r"E:\jin\netclass"
sys.path.insert(0, APP)
import reparse_pdf_img as pdfimg
import parser

MEDIA = os.path.join(APP, "data", "media")
BAK = os.path.join(APP, "data", "backup")
TMP = os.path.join(APP, "data", "export", "_g0tmp")
IMG_RE = re.compile(r'【IMG:([^】]+)】')
BROKEN_RE = re.compile(r'【IMG:[^】\s]*')


def split_tokens(stem):
    toks, pos = [], 0
    for m in IMG_RE.finditer(stem or ''):
        txt = (stem or '')[pos:m.start()]
        if txt.strip():
            toks.append(('t', txt))
        toks.append(('i', m.group(1)))
        pos = m.end()
    tail = (stem or '')[pos:]
    if tail.strip():
        toks.append(('t', tail))
    return toks


def merge_tokens(toks):
    out = []
    for k, v in toks:
        if k == 't' and out and out[-1][0] == 't':
            out[-1] = ('t', out[-1][1] + v)
        else:
            out.append((k, v))
    return out


def clean_old(stem):
    """去掉旧标记（含残缺标记），保留纯文本"""
    s = stem or ''
    s = IMG_RE.sub('', s)          # 先删完整标记
    s = BROKEN_RE.sub('', s)       # 再删残缺标记（缺右括号的）
    s = re.sub(r'[ \t]*【IMG:[^】]*$', '', s)
    # 删孤立右括号（前 40 字内没有左括号的才是残渣，「【深学汇】」这类成对的不动）
    buf = []
    for i, ch in enumerate(s):
        if ch == '】' and '【' not in s[max(0, i - 40):i]:
            continue
        buf.append(ch)
    s = ''.join(buf)
    s = re.sub(r'[ \t]{2,}', ' ', s)
    return s


PUNCT = '．.、，。：:；;（）()'


def _probe_find(out, probe, cursor):
    """先精确匹配，再放宽标点差异匹配；失败返回 -1"""
    if not probe:
        return -1
    i = out.find(probe, cursor)
    if i >= 0:
        return i
    pat = ''.join((r'[%s]' % re.escape(PUNCT)) if c in PUNCT else re.escape(c) for c in probe)
    m = re.search(pat, out[cursor:])
    return cursor + m.start() if m else -1


def insert_imgs2(out, new_stem):
    """按文本段锚点，把 new_stem 里的图插进 out 对应位置"""
    toks = merge_tokens(split_tokens(new_stem))
    segs, cursor, pending = [], 0, []
    for k, v in toks:
        if k == 'i':
            pending.append(v)
            continue
        probe = re.sub(r'\s+', '', v)[:12]
        idx = _probe_find(out, probe, cursor)
        if idx < 0:
            # 锚点找不到就留到末尾一起放，绝不回插到前面
            continue
        end = idx + len(probe)
        segs.append((end, pending))
        pending = []
        cursor = end
    if pending:
        segs.append((len(out), pending))
    res = out
    for pos, imgs in sorted(segs, key=lambda x: -x[0]):
        for fn in reversed(imgs):
            res = res[:pos] + ' 【IMG:%s】 ' % fn + res[pos:]
    return res


def plan(rid, con):
    row = con.execute("select id,name,path,subject from resources where id=?", (rid,)).fetchone()
    if not row:
        return None, '无此资源'
    md = os.path.join(MEDIA, str(rid))
    tmp = os.path.join(TMP, str(rid))
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp, exist_ok=True)
    lines, nimg = pdfimg.lines_with_images(row['path'], tmp, 'g%db' % rid)
    qs = parser.try_multi_set(lines, subject=row['subject'] or '数学', unit_hint='')
    if qs is None:
        qs = parser.parse_lines(lines, unit_hint='', subject=row['subject'] or '数学')
    cand = [q for q in qs if '【IMG:' in (q.get('stem') or '')]
    empty = [f for f in os.listdir(tmp) if os.path.getsize(os.path.join(tmp, f)) == 0]
    info = dict(rid=rid, name=row['name'] or '', md=md, tmp=tmp, nimg=nimg,
                nq=len(qs), ncand=len(cand), empty=empty)
    olds = con.execute("select id,seq,stem,images from questions where resource_id=? order by seq", (rid,)).fetchall()
    used, items, unmatched, skipped_fig = set(), [], [], 0
    for o in olds:
        # 题干已有【FIG:】的题前序人工修过图，一律不动
        if '【FIG:' in (o['stem'] or ''):
            skipped_fig += 1
            continue
        old_imgs = json.loads(o['images'] or '[]')
        best, bi = None, -1.0
        for i, c in enumerate(cand):
            if i in used:
                continue
            r = difflib.SequenceMatcher(None, clean_old(o['stem']), clean_old(c['stem'])).ratio()
            if r > bi:
                best, bi = i, r
        if best is None or bi < 0.5:
            if old_imgs:
                unmatched.append((o['id'], o['seq'], round(bi, 2), old_imgs))
            continue
        used.add(best)
        new_stem = insert_imgs2(clean_old(o['stem']), cand[best]['stem'])
        new_imgs = IMG_RE.findall(new_stem)
        # 去掉库里没有的、0 字节的
        good = [f for f in new_imgs if os.path.exists(os.path.join(tmp, f)) and os.path.getsize(os.path.join(tmp, f)) > 0]
        bad = [f for f in new_imgs if f not in good]
        if len(good) != len(new_imgs):
            new_stem = good and new_stem or new_stem
            for f in bad:
                new_stem = re.sub(r'[ \t]*【IMG:%s】[ \t]*' % re.escape(f), '', new_stem)
        items.append(dict(id=o['id'], seq=o['seq'], old=old_imgs, new=good,
                          stem=new_stem, sim=round(bi, 2), dropped=bad))
    info['items'] = items
    info['unmatched'] = unmatched
    info['skipped_fig'] = skipped_fig
    return info, None


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    vols = [int(x) for x in sys.argv[2:]] or [17648, 17786, 51553, 51550]
    con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
    con.row_factory = sqlite3.Row
    for rid in vols:
        info, err = plan(rid, con)
        print("=" * 76)
        if err:
            print("卷 %s %s" % (rid, err)); continue
        print("卷 %s %s" % (rid, info['name'][:44]))
        print("  重切 %d 张 / 空 %d / 重解 %d 题 / 带图 %d 题 / 库里 %d 题 / 跳过已配【FIG】%d 题"
              % (info['nimg'], len(info['empty']), info['nq'], info['ncand'],
                 len(info['items']) + len(info['unmatched']), info['skipped_fig']))
        if info['empty']:
            print("  !! 仍有 0 字节:", info['empty'][:6])
        ch = [it for it in info['items'] if it['old'] != it['new']]
        print("  图引用变化 %d 题:" % len(ch))
        for it in ch:
            flag = "  丢掉空图%s" % it['dropped'] if it['dropped'] else ""
            print("   #%s seq%s %s -> %s (%.2f)%s" % (it['id'], it['seq'], it['old'], it['new'], it['sim'], flag))
        if info['unmatched']:
            print("  !! 未匹配但有旧图 %d 题:" % len(info['unmatched']))
            for u in info['unmatched']:
                print("     #%s seq%s 相似%.2f 旧图%s" % u)
        if mode == 'run':
            if info['empty']:
                print("  => 跳过写库（重切仍有 0 字节）")
                continue
            ts = time.strftime('%Y%m%d_%H%M%S')
            bdir = os.path.join(BAK, '_g0_%d_%s' % (rid, ts))
            if os.path.isdir(info['md']):
                shutil.copytree(info['md'], bdir)
            n = 0
            for it in info['items']:
                con.execute("update questions set stem=?, images=?, cond_bad=? where id=?",
                            (it['stem'], json.dumps(it['new'], ensure_ascii=False),
                             0 if it['new'] else (1 if '如图' in it['stem'] else 0), it['id']))
                n += 1
            con.commit()
            # 只移入新文件（g{rid}b 前缀），不动旧图，未匹配题的旧引用保持原样
            if not os.path.isdir(info['md']):
                os.makedirs(info['md'], exist_ok=True)
            for f in os.listdir(info['tmp']):
                dst = os.path.join(info['md'], f)
                if os.path.exists(dst):
                    os.remove(dst)
                shutil.move(os.path.join(info['tmp'], f), dst)
            print("  => 已写 %d 题，新图 %d 张已放入（旧图未动），备份 %s"
                  % (n, len(os.listdir(info['md'])), bdir))
    con.close()


if __name__ == '__main__':
    main()
