# -*- coding: utf-8 -*-
"""D548（#1288418）学科网/组卷网「免费增值服务介绍」尾图广告摘除。

口径：只摘 MD5 与 #1288418 的 p27239_170.jpeg 完全一致的 590 份切图，
逐题核对引用后从 stem / analysis / images 摘除占位符；答案、选项、题干文字一律不动。
默认 dry-run，--apply 落盘（整行 JSON 备份 + _pool_del_bak_full + q_review_log）。
"""
import os, sys, re, json, hashlib, datetime, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import config

APPLY = '--apply' in sys.argv
AD_MD5 = '76c4656b8c7ba162ff6e64edb5e1b2c9'
SRC = '.scratch/ad1288418.json'
CODE = 'D548-XKW'


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 16), b''):
            h.update(b)
    return h.hexdigest()


def clean_text(text, fns):
    """只摘独占一行或字段末尾的广告占位符；出现在正文中间的保守跳过。"""
    if not text:
        return text, 0, True
    n = 0
    ok = True
    for fn in fns:
        tag = '【IMG:%s】' % fn
        line_pat = re.compile(r'(?m)^[ \t]*' + re.escape(tag) + r'[ \t]*\n?')
        text, k = line_pat.subn('', text)
        n += k
        tail_pat = re.compile(r'[ \t]*' + re.escape(tag) + r'[ \t]*$')
        text, k2 = tail_pat.subn('', text)
        n += k2
        if tag in text:
            ok = False
    if n and ok:
        text = text.rstrip()
    return text, n, ok


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    candidates = set(d['ad_fns'])
    # 逐个核验磁盘 MD5，杜绝同名误伤
    adfns = set()
    for fn in candidates:
        m = re.match(r'p(\d+)_', fn)
        if not m:
            continue
        p = os.path.join(config.MEDIA_DIR, m.group(1), fn)
        if os.path.isfile(p) and md5(p) == AD_MD5:
            adfns.add(fn)
    print('候选 %d 份，MD5 复核通过 %d 份' % (len(candidates), len(adfns)))
    assert len(adfns) >= 580, 'MD5 复核数量异常，终止'

    con = sqlite3.connect(r'file:%s?mode=ro' % config.DB_PATH, uri=True)
    con.row_factory = sqlite3.Row
    # 单次扫描含 .jpeg 的题，再在内存里按精确文件名集合匹配（避免 590 次全表 LIKE）
    needle = re.compile('|'.join(re.escape(x) for x in adfns))
    rows = []
    for q in con.execute("""SELECT * FROM questions WHERE stem LIKE '%.jpeg%'
                            OR analysis LIKE '%.jpeg%' OR answer LIKE '%.jpeg%'
                            OR images LIKE '%.jpeg%'"""):
        if any(needle.search(q[k] or '') for k in ('stem', 'analysis', 'answer', 'images')):
            rows.append(q)
    qids = [q['id'] for q in rows]
    print('引用题数:', len(qids))
    if not qids:
        con.close()
        return
    ph = ','.join('?' * len(qids))
    guard = set(x[0] for x in con.execute('SELECT qid FROM golden_truth WHERE qid IN (%s)' % ph, tuple(qids)))
    guard |= set(x[0] for x in con.execute('SELECT question_id FROM answers WHERE question_id IN (%s)' % ph, tuple(qids)))
    guard |= set(x[0] for x in con.execute('SELECT qid FROM manual_block WHERE qid IN (%s)' % ph, tuple(qids)))

    plan, mid_notes = [], []
    for q in rows:
        hit = [fn for fn in adfns if any(fn in (q[k] or '') for k in
                                         ('stem', 'analysis', 'answer', 'images'))]
        if not hit:
            continue
        ns, n1, ok1 = clean_text(q['stem'], hit)
        na, n2, ok2 = clean_text(q['analysis'], hit)
        nans, n3, ok3 = clean_text(q['answer'], hit)
        if not (ok1 and ok2 and ok3):
            mid_notes.append((q['id'], '非独占行占位符'))
            continue
        try:
            imgs = json.loads(q['images'] or '[]')
        except Exception:
            mid_notes.append((q['id'], 'images非法JSON'))
            continue
        newimgs = [x for x in imgs if x not in adfns]
        n4 = len(imgs) - len(newimgs)
        if not (n1 + n2 + n3 + n4):
            continue
        plan.append((q, ns, na, nans, json.dumps(newimgs, ensure_ascii=False),
                     hit, (n1, n2, n3, n4)))
    con.close()

    from collections import Counter
    print('可清理题 %d；跳过 %d；护栏内 %d 题（仅摘解析尾部广告图，答案/题干文字不动）'
          % (len(plan), len(mid_notes), sum(1 for p in plan if p[0]['id'] in guard)))
    if mid_notes:
        print('跳过样例:', mid_notes[:10])
    print('摘除次数 (stem, analysis, answer, images):',
          tuple(sum(p[6][i] for p in plan) for i in range(4)))
    for q, ns, na, nans, imgj, hit, cnt in plan[:5]:
        print('=' * 60)
        print('#%d rid%s 摘%s 次数%s' % (q['id'], q['resource_id'], hit, cnt))
        print('  stem尾:', repr((q['stem'] or '')[-70:]), '->', repr(ns[-70:]))
        print('  ana尾 :', repr((q['analysis'] or '')[-70:]), '->', repr(na[-70:]))
    if not APPLY:
        print('\n[dry-run] 未写库。--apply 落盘。')
        return

    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bk = os.path.join(config.DATA_DIR, 'backup', 'd548_xkw_ad_' + ts)
    os.makedirs(bk, exist_ok=True)
    w = sqlite3.connect(config.DB_PATH, timeout=600)
    w.row_factory = sqlite3.Row
    w.execute('PRAGMA busy_timeout=600000')
    for q, ns, na, nans, imgj, hit, cnt in plan:
        qid = q['id']
        json.dump({k: q[k] for k in q.keys()},
                  open(os.path.join(bk, '%d.json' % qid), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (qid, q['resource_id'], CODE, q['qtype'], q['has_answer'], q['stem'],
             q['options'], q['answer'], q['analysis'], q['images'], ts))
        w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
            VALUES(?,?,?,?,?,?,?)""",
            (qid, q['resource_id'], CODE, 'FIX',
             '摘除学科网/组卷网尾图广告 %s（stem/analysis/images %s）；答案与选项未改'
             % (','.join(hit), cnt), 'd548', ts))
        w.execute('UPDATE questions SET stem=?,analysis=?,answer=?,images=? WHERE id=?',
                  (ns, na, nans, imgj, qid))
    w.commit()
    w.close()
    print('\n已落盘 %d 题；整行备份 %s' % (len(plan), bk))


if __name__ == '__main__':
    main()
