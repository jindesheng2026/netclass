# -*- coding: utf-8 -*-
"""答案单独文件卷 标注：is_answer_key=1（v2）

两路判据，取并集，但都要过「不像题面」这一关，防止把「试题+答案合并版」标成答案卷：
A. 命名属于答案文件（（答案）/答案版/参考答案/评分标准/（解析）/解析版/答案解析/答案$ …），
   排除 含答案/附答案/带答案/及答案/含解析/解析式/学生版/无答案；
   且能在库里找到主干相同的试卷卷（difflib≥0.75，同 subject，该试卷在池题≥3）；
B. 内容判据：本卷在池题≥5，且其中「像题干」的比例<0.35（答案卷题面多是「解：…」「答：…」「1. B」或纯答案值）。

dry 出清单，--apply 写库（备份 _anskey_label_bak）。
"""
import os, sys, re, csv, json, sqlite3, argparse, collections, difflib, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'data', 'app.db')

ANS_NAME = re.compile(u'（\\s*答案\\s*）|\\(\\s*答案\\s*\\)|答案版|参考答案|评分标准|评分细则|答案与解析|答案及评分|'
                      u'（\\s*解析\\s*）|\\(\\s*解析\\s*\\)|解析版|答案解析|答案$|解析$|（答案及解析）')
# 只有「答案类」命名才算答案单独文件；「解析版/精品解析」多为含完整题目的解析卷，不标
ANS_STRONG = re.compile(u'（\\s*答案\\s*）|\\(\\s*答案\\s*\\)|答案版|参考答案|评分标准|评分细则|（答案及解析）|答案$')
# 试题卷里也会出现这些词，用于判定它其实是「试题+答案合并版」
BAD_NAME = re.compile(u'含答案|附答案|带答案|及答案|有答案|含解析|附解析|有解析|解析式|学生版|无答案|不含答案|教师版|空白版')
TAG = re.compile(u'（\\s*答案\\s*）|\\(\\s*答案\\s*\\)|答案版|参考答案|评分标准|评分细则|答案与解析|答案及评分标准|'
                 u'（\\s*解析\\s*）|\\(\\s*解析\\s*\\)|解析版|答案解析|（答案及解析）|答案|解析')
HEAD_ANS = re.compile(u'^\\s*(?:★\\s*)?(?:【\\s*(?:解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                      u'(?:解析|解答|答案|详解|分析|点评)[:：]|(?:解|答)[:：])')
STEM_LIKE = re.compile(u'[？?]|（\\s*）|\\(\\s*\\)|____|下列|选择|填空|判断|计算|求|已知|如图|简述|说明')


def core(name):
    s = os.path.splitext(name or u'')[0]
    s = TAG.sub(u' ', s)
    s = re.sub(u'[\\s_\\-—·]+', u' ', s).strip()
    return s


def stem_like(stem):
    s = stem or u''
    if HEAD_ANS.search(s):
        return False
    if not STEM_LIKE.search(s) and len(s) < 12:
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    qs = c.execute("SELECT id,name,path,subject,question_count,answer_count,is_answer_key FROM resources").fetchall()
    pool = collections.Counter()
    sl = collections.Counter()
    for r in c.execute("SELECT resource_id AS rid, stem FROM questions WHERE pickable=1"):
        pool[r['rid']] += 1
        if stem_like(r['stem']):
            sl[r['rid']] += 1

    # 试卷卷索引（在池题>=3、名字不是答案文件）；按主干前 6 字分桶，避免全量两两比对
    exam = collections.defaultdict(list)
    buckets = collections.defaultdict(list)
    for r in qs:
        nm = r['name'] or u''
        if not nm or ANS_NAME.search(nm):
            continue
        if pool.get(r['id'], 0) < 3:
            continue
        k = core(nm)
        exam[r['subject'] or u''].append((k, r['id'], nm))
        buckets[(r['subject'] or u'', k[:6])].append((k, r['id'], nm))

    hits = {}
    # A 路：命名 + 同源试卷（只在同一「前6字」桶里比，找不到再退到主干长度±4 的同 subject 列表，
    # 且只挑主干与答案卷主干长度相差不超过 6 字的）
    for r in qs:
        nm = r['name'] or u''
        if r['is_answer_key'] or not nm or BAD_NAME.search(nm) or not ANS_STRONG.search(nm):
            continue
        n = pool.get(r['id'], 0)
        # 本卷题面像题干的比例过高 → 其实是「试题+答案合并版」，不能当答案卷
        if n >= 5 and sl.get(r['id'], 0) / float(n) > 0.55:
            continue
        k = core(nm)
        if len(k) < 5:
            continue
        cand = list(buckets.get((r['subject'] or u'', k[:6]), []))
        if not cand:
            cand = [x for x in exam.get(r['subject'] or u'', []) if abs(len(x[0]) - len(k)) <= 4]
        best = None
        for k2, rid2, nm2 in cand[:400]:
            if rid2 == r['id']:
                continue
            sc = difflib.SequenceMatcher(None, k, k2).ratio()
            if sc >= 0.75 and (best is None or sc > best[0]):
                best = (sc, rid2, nm2)
        if best:
            hits[r['id']] = {'how': u'命名+同源配对(%.2f)' % best[0], 'pair': best[1], 'pair_name': best[2]}
    # B 路：内容判据
    for r in qs:
        if r['is_answer_key']:
            continue
        n = pool.get(r['id'], 0)
        if n < 5:
            continue
        ratio = sl.get(r['id'], 0) / float(n)
        if ratio < 0.35:
            rec = hits.get(r['id'])
            if rec:
                rec['how'] += u' + 内容(像题干%.0f%%)' % (ratio * 100)
            else:
                hits[r['id']] = {'how': u'内容判据(在池%d题，像题干%.0f%%)' % (n, ratio * 100),
                                 'pair': 0, 'pair_name': u''}

    out = os.path.join(BASE, 'data', 'export', u'答案单独文件卷标is_answer_key清单_20261212.csv')
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'卷ID', u'卷名', u'学科', u'在池题', u'像题干题', u'配对试卷ID', u'配对卷名', u'判据'])
        for rid, v in sorted(hits.items(), key=lambda t: t[0]):
            r = c.execute("SELECT name,subject FROM resources WHERE id=?", (rid,)).fetchone()
            w.writerow([rid, r['name'], r['subject'], pool.get(rid, 0), sl.get(rid, 0),
                        v['pair'] or u'', v['pair_name'], v['how']])
    print(u'候选 %d 卷 -> %s' % (len(hits), out))
    print(u'  命名+同源: %d，仅内容判据: %d' % (
        sum(1 for v in hits.values() if u'命名' in v['how']), sum(1 for v in hits.values() if u'内容判据' in v['how'] and u'命名' not in v['how'])))
    for rid, v in list(sorted(hits.items()))[:12]:
        r = c.execute("SELECT name FROM resources WHERE id=?", (rid,)).fetchone()
        print(u'  %s %s | %s' % (rid, (r['name'] or u'')[:44], v['how']))
    if not a.apply:
        print(u'（dry run，未写库）')
        return
    now = datetime.datetime.now().isoformat(timespec='seconds')
    c.execute('CREATE TABLE IF NOT EXISTS _anskey_label_bak(rid INT PRIMARY KEY, old INT, name TEXT, at TEXT)')
    for rid in hits:
        old = c.execute('SELECT is_answer_key FROM resources WHERE id=?', (rid,)).fetchone()[0]
        nm = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()[0]
        c.execute('INSERT OR REPLACE INTO _anskey_label_bak(rid,old,name,at) VALUES(?,?,?,?)', (rid, old, nm, now))
        c.execute('UPDATE resources SET is_answer_key=1 WHERE id=?', (rid,))
    c.commit()
    print(u'已标 %d 卷；现 is_answer_key=1 共 %d 卷' % (
        len(hits), c.execute('SELECT COUNT(*) FROM resources WHERE is_answer_key=1').fetchone()[0]))


if __name__ == '__main__':
    main()
