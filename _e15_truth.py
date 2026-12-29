# -*- coding: utf-8 -*-
"""D409：回到原卷内联答案取真值，判定「答案错位」谁对
做法：按题干定位到原卷行位置 → 取该题所在段落里的【答案】内容（截到【分析】/【解析】/【详解】/【点睛】）
     → 与库值、沙盒值三方比对
输出：data/export/答案错位真值_<ts>.json
用法：python _e15_truth.py --rids 739475 26255 --file data/export/replay_manualjudge_xxx.json
"""
import os, sys, re, json, time, argparse, sqlite3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textkit
import db as _db

STOP = ('【分析】', '【解析】', '【详解】', '【点睛】', '【解答】', '【点评】', '【小问', '【答案】')
NORM = re.compile(r'[\s\u3000:：，,。．.、；;（）()【】\[\]]')


def norm(s):
    return NORM.sub('', s or '')


def head_of(stem, n=14):
    s = norm(stem)
    return s[:n] if len(s) >= n else s


def find_seg(lines, head, starts):
    """在 lines 里找题干开头，返回 (起点行, 终点行)"""
    if not head:
        return None
    for i, ln in enumerate(lines):
        if head in norm(ln):
            return i
    for i, ln in enumerate(lines):
        if head[:10] and head[:10] in norm(ln):
            return i
    return None


def pick_answer(seg_text):
    idx = seg_text.find('【答案】')
    if idx < 0:
        return None
    body = seg_text[idx + len('【答案】'):]
    for k in STOP:
        if k == '【答案】':
            continue
        p = body.find(k)
        if p >= 0:
            body = body[:p]
    body = body.strip(' \u3000:：;；,，')
    body = re.sub(r'[ \t]+', ' ', body).strip()
    # 去掉段落尾部混进来的页码（纯数字行）与页脚
    lines = [l.strip() for l in body.split('\n')]
    while lines and (re.fullmatch(r'-?\d{1,4}', lines[-1]) or not lines[-1]):
        lines.pop()
    body = '\n'.join(lines).strip()
    return body[:300] or None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rids', nargs='*', type=int)
    ap.add_argument('--file')
    ap.add_argument('--maxgap', type=int, default=200)
    a = ap.parse_args()
    p = a.file or \
        sorted(f for f in __import__('glob').glob(r'data/export/replay_manualjudge_*.json'))[-1]
    d = json.load(open(p, encoding='utf-8'))

    conn = sqlite3.connect(_db.DB_PATH)
    conn.execute('PRAGMA busy_timeout=900000')
    rids = a.rids or sorted({v['id'] for v in d['vols']}, key=lambda r: -sum(
        1 for v in d['vols'] if v['id'] == r for x in v['diffs'] if x['cls'] == '都像答案但不同'))
    out = []
    for rid in rids:
        row = conn.execute('SELECT name,path,ext FROM resources WHERE id=?', (rid,)).fetchone()
        if not row:
            print('%s 无此卷' % rid)
            continue
        name, path, ext = row
        if not os.path.exists(path):
            print('%s 源文件缺失：%s' % (rid, path))
            continue
        md = os.path.join('data', 'media', str(rid))
        try:
            lines, _ = textkit.extract_text_lines(path, md, 'p%d' % rid)
        except Exception as e:
            print('%s 抽取失败 %s' % (rid, e))
            continue
        joined = '\n'.join(lines)
        qs = conn.execute('SELECT id,seq,src_seq,stem,answer FROM questions WHERE resource_id=? '
                          'ORDER BY seq', (rid,)).fetchall()
        locs = {}
        for qid, seq, src_seq, stem, ans in qs:
            loc = find_seg(lines, head_of(stem), None)
            locs[qid] = loc
        # 按行号排序，段落终点 = 下一题的起点行
        ordered = sorted([(l, q[0]) for q in qs for l in [locs.get(q[0])] if l is not None])
        nxt = {}
        for k, (l, qid) in enumerate(ordered):
            nxt[qid] = ordered[k + 1][0] if k + 1 < len(ordered) else None
        items = []
        for v in d['vols']:
            if v['id'] != rid:
                continue
            for x in v['diffs']:
                if x['cls'] != '都像答案但不同':
                    continue
                q = [r for r in qs if r[1] == x['src_seq'] or r[2] == x['src_seq']]
                if not q:
                    continue
                qid, seq, src, stem, ans = q[0]
                loc = locs.get(qid)
                truth = None
                if loc is not None:
                    end = min(len(lines), loc + a.maxgap)
                    seg = '\n'.join(lines[loc:end])
                    truth = pick_answer(seg)
                same = lambda s: norm(s or '') == norm(truth or '')
                verdict = '无内联答案' if not truth else (
                    '库对' if same(x['lib']) else ('沙盒对' if same(x['box']) else '两边都不是'))
                items.append({'seq': x['src_seq'], 'qtype': x['qtype'], 'lib': x['lib'],
                              'box': x['box'], 'truth': truth, 'verdict': verdict,
                              'stem': (stem or '')[:50]})
        n = {k: sum(1 for i in items if i['verdict'] == k) for k in
             ('库对', '沙盒对', '两边都不是', '无内联答案')}
        print('%s %-40s 差异%2d  %s' % (rid, name[:38], len(items), n))
        out.append({'rid': rid, 'name': name, 'path': path, 'items': items})
    conn.close()
    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '答案错位真值_%s.json' % ts)
    json.dump({'at': ts, 'vols': out}, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→', fp)


if __name__ == '__main__':
    main()
