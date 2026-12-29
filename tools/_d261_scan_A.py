# -*- coding: utf-8 -*-
"""D261-A v2：扫「答案表型」卷（严格判据）
判据（三条全过才算 A 型）：
  1. 卷内选择题题干 >= 5（排除"答案文件卷"被当试卷解析的情况）
  2. 文本里存在「参考答案/答案与解析」段（取最后一个命中）
  3. 该段能解析出 >=5 条答案，且 key 落在库内 seq 集合内的比例 >= 50%
用法：
  --dist / --limit N / --ext .pdf,.docx
"""
import sys, os, csv, json, sqlite3, re, time
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

CSV = r'E:\jin\netclass\data\export\D261_答案缺失嫌疑卷.csv'
CACHE = r'E:\jin\netclass\data\export\_d261_A_scan2.json'
CACHE_DIR = r'E:\jin\netclass\data\media\_d261A'

ARG = sys.argv[1:]
rowscsv = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
print('名单 %d 卷' % len(rowscsv))

LIM = 10**9
if '--limit' in ARG:
    LIM = int(ARG[ARG.index('--limit') + 1])
EXT = None
if '--ext' in ARG:
    EXT = [x.strip().lower() for x in ARG[ARG.index('--ext') + 1].split(',')]

done = {}
if os.path.exists(CACHE):
    done = json.load(open(CACHE, encoding='utf-8'))
print('缓存已有 %d 卷' % len(done))

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row


def parse_table(lines):
    ans = {}
    for i, t in enumerate(lines):
        nums = [int(x) for x in re.findall(r'\d{1,3}', t or '')]
        if len(nums) < 5:
            continue
        if len(re.findall(r'\d{1,3}\s*[|｜]', t)) < 5:
            continue
        if not all(nums[k + 1] == nums[k] + 1 for k in range(len(nums) - 1)):
            continue
        n = len(nums)
        for j in range(i + 1, min(i + 3, len(lines))):
            a = re.findall(r'[A-D]\b', lines[j] or '')
            if len(a) >= n - 1:
                for k, num in enumerate(nums[:len(a)]):
                    ans.setdefault(num, a[k].upper())
                return ans
    pairs = re.findall(r'(\d{1,3})\s*[.．、:：]\s*([A-D])\b', '\n'.join(lines))
    if len(pairs) >= 5:
        for num, a in pairs:
            ans.setdefault(int(num), a)
    return ans


def scan_one(rid, path, seqset, nch):
    if nch < 5:
        return {'rid': rid, 'nch': nch, 'verdict': 'nochoice'}
    try:
        lines, _ = textkit.extract_text_lines(path, CACHE_DIR, 'p%d' % rid)
    except Exception as e:
        return {'rid': rid, 'err': str(e)[:60], 'verdict': 'extract_fail'}
    st = -1
    for i, t in enumerate(lines):
        if re.search(r'参考答案|答案与解析', (t or '')):
            st = i
    if st < 0:
        return {'rid': rid, 'nch': nch, 'verdict': 'no_ans_section'}
    ans = parse_table(lines[st:])
    if len(ans) < 5:
        return {'rid': rid, 'nch': nch, 'st': st, 'na': len(ans), 'verdict': 'no_table'}
    hit = sum(1 for k in ans if k in seqset)
    rate = hit / len(ans)
    v = 'A' if rate >= 0.5 else 'key_mismatch'
    return {'rid': rid, 'nch': nch, 'st': st, 'na': len(ans), 'hit': hit,
            'rate': round(rate, 3), 'lo': min(ans), 'hi': max(ans), 'verdict': v}


t0 = time.time()
cnt = 0
for r in rowscsv:
    rid = int(r['rid'])
    if str(rid) in done:
        continue
    if cnt >= LIM:
        break
    if EXT is not None:
        e = os.path.splitext(r['name'] or '')[1].lower()
        if e not in EXT:
            continue
    p = con.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
    if not p or not p['path']:
        done[str(rid)] = {'rid': rid, 'verdict': 'nopath'}
        continue
    seqs = [x[0] for x in con.execute('SELECT seq FROM questions WHERE resource_id=?', (rid,))]
    nch = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND qtype IN ("choice","multi")',
                      (rid,)).fetchone()[0]
    done[str(rid)] = scan_one(rid, p['path'], set(seqs), nch)
    cnt += 1
    if cnt % 25 == 0:
        json.dump(done, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
        print('  %d 卷 / %.0f 秒' % (cnt, time.time() - t0))

json.dump(done, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)

vals = list(done.values())
A = [v for v in vals if v.get('verdict') == 'A']
cnts = {}
for v in vals:
    cnts[v.get('verdict')] = cnts.get(v.get('verdict'), 0) + 1
print('\n判定分布:', cnts)
print('A 型 %d 卷，可回填题数 %d（占名单已扫 %d 卷）' % (len(A), sum(v['hit'] for v in A), len(vals)))
for v in A[:8]:
    print('  rid%-6s na%-4s 命中%s%% seq%s..%s' % (v['rid'], v['na'], int(v['rate'] * 100), v['lo'], v['hi']))
