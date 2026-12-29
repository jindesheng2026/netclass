# -*- coding: utf-8 -*-
"""体检：answer / analysis 两个字段的【IMG 标记健康度 + 缺图统计（只看不改）"""
import os, re, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import db

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, 'data', 'media')

IMGBAD = re.compile(r'【IMG[^:：】]{1,8}[:：]')
IMGFULL = re.compile(r'【IMG[:：]\s*([^】\s]+?)\s*】')

def segs_unclosed(txt, tag='【IMG'):
    """按段判断未闭合：每个【IMG 到下一个【IMG 或串尾，段内无 】 即未闭合"""
    out = []
    if not txt:
        return out
    idx = 0
    positions = []
    while True:
        i = txt.find(tag, idx)
        if i < 0:
            break
        positions.append(i)
        idx = i + 1
    for k, p in enumerate(positions):
        end = positions[k+1] if k+1 < len(positions) else len(txt)
        seg = txt[p:end]
        if '】' not in seg:
            out.append(seg[:60])
    return out

# 目录索引缓存
dir_cache = {}
def files_in(rid):
    if rid in dir_cache:
        return dir_cache[rid]
    d = os.path.join(MEDIA, str(rid))
    s = set()
    if os.path.isdir(d):
        try:
            s = set(os.listdir(d))
        except Exception:
            s = set()
    dir_cache[rid] = s
    return s

def resolve(rid, fn):
    """按 app.py 的 _media_name 逻辑：wmf/emf -> 同名 png；返回 (ok, kind)"""
    rid = str(rid)
    if fn in files_in(rid):
        return True, 'direct'
    low = fn.lower()
    if low.endswith('.wmf') or low.endswith('.emf'):
        base = fn.rsplit('.', 1)[0]
        for ext in ('.png', '.jpg', '.jpeg', '.gif', '.PNG'):
            if base + ext in files_in(rid):
                return True, 'alt' + ext
    return False, ''

stat = {'answer': collections.Counter(), 'analysis': collections.Counter()}
bad_rows = []
miss_rows = []
wmf_only = collections.Counter()

rows = db.qall("SELECT id, resource_id AS rid, seq, answer, analysis FROM questions "
               "WHERE (answer LIKE '%【IMG%') OR (analysis LIKE '%【IMG%')")
print('带图标记题目数:', len(rows))

for r in rows:
    qid, rid, seq = r['id'], r['rid'], r['seq']
    for field in ('answer', 'analysis'):
        txt = r[field] or ''
        if '【IMG' not in txt:
            continue
        stat[field]['题'] += 1
        unc = segs_unclosed(txt)
        if unc:
            stat[field]['未闭合'] += len(unc)
            bad_rows.append({'qid': qid, 'rid': rid, 'seq': seq, 'field': field,
                             'seg': unc[0]})
        # 完整标记（含污染型，归一化后取）
        norm = IMGBAD.sub('【IMG:', txt)
        for m in IMGFULL.finditer(norm):
            fn = m.group(1).strip()
            stat[field]['图'] += 1
            ok, kind = resolve(rid, fn)
            if not ok:
                stat[field]['缺图'] += 1
                # 按文件名里的卷号找源
                mm = re.match(r'p(\d+)_', fn)
                src = mm.group(1) if mm else ''
                found = False
                if src and src != str(rid):
                    ok2, _ = resolve(src, fn)
                    found = ok2
                if not found and src:
                    wmf_only['other'] += 1
                miss_rows.append({'qid': qid, 'rid': rid, 'seq': seq, 'field': field,
                                  'fn': fn, 'src_rid': src, 'salvage': bool(found)})
            elif kind.startswith('alt'):
                stat[field]['走png替身'] += 1

print('--- 统计 ---')
for f, c in stat.items():
    print(f, dict(c))
print('缺图可捞:', sum(1 for x in miss_rows if x['salvage']), '/', len(miss_rows))

with open(os.path.join(ROOT, 'data', '_ana_imgchk2.json'), 'w', encoding='utf-8') as fp:
    json.dump({'stat': {k: dict(v) for k, v in stat.items()},
               'bad': bad_rows, 'miss': miss_rows}, fp, ensure_ascii=False, indent=1)
print('bad_seg 名单:', len(bad_rows), '缺图明细:', len(miss_rows))
