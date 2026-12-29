# -*- coding: utf-8 -*-
"""答案错位定点修复（口径 A：保守覆盖）

规则（只动 answer / analysis / has_answer 三列，stem/options/images 一律不碰）：
  新解析抽到答案 且 与旧不同  -> 覆盖
  新解析抽到答案 且 与旧相同  -> 不动
  新解析抽不到（空）           -> 保留旧答案，题号记入 data/_ans_review.json 待复核
题位对齐不用 seq，改用「题干前 16 字」一对一匹配，避免切题差异造成新的错配。

用法:
  python tools/repair_answers.py --dry --limit 100
  python tools/repair_answers.py --run --w 4
"""
import os, sys, json, re, time, sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
MEDIA = os.path.join(ROOT, 'data', 'media')
REVIEW = os.path.join(ROOT, 'data', '_ans_review.json')
DONE = os.path.join(ROOT, 'data', '_ans_fix_done.jsonl')
IMG_RE = re.compile(r'【IMG:[^】]*】')


def key_of(stem):
    s = IMG_RE.sub(' ', stem or '')
    s = re.sub(r'\s+', '', s)
    return s[:16]


def work(rid):
    """返回 (rid, 覆盖数, 相同数, 待复核数, 错误)"""
    import textkit, parser
    db = sqlite3.connect(DB, timeout=30)
    db.row_factory = sqlite3.Row
    try:
        r = dict(db.execute("select * from resources where id=?", (rid,)).fetchone())
        if not r or not os.path.exists(r['path']):
            return (rid, 0, 0, 0, '文件缺失')
        old = [dict(x) for x in db.execute(
            "select id,stem,answer,analysis,has_answer from questions where resource_id=? order by seq", (rid,))]
        if not old:
            return (rid, 0, 0, 0, '')
        media_dir = os.path.join(MEDIA, str(rid))
        os.makedirs(media_dir, exist_ok=True)
        lines, _ = textkit.extract_text_lines(r['path'], media_dir, 'p%d' % rid)
        if sum(len(x) for x in lines) < 150:
            return (rid, 0, 0, 0, '文本过少')
        qs = parser.parse_lines(lines, unit_hint=r.get('unit') or '', subject=r.get('subject') or '')
        if not qs:
            return (rid, 0, 0, 0, '')

        # 题干前 16 字一对一配对
        bucket = {}
        for i, q in enumerate(qs):
            bucket.setdefault(key_of(q.get('stem')), []).append(i)
        pairs = []
        for oi, o in enumerate(old):
            cand = bucket.get(key_of(o['stem']))
            if cand:
                pairs.append((oi, cand.pop(0)))

        hit = same = review = 0
        upd = []
        for oi, qi in pairs:
            o, n = old[oi], qs[qi]
            na = (n.get('answer') or '').strip()
            oa = (o['answer'] or '').strip()
            if not na:
                if oa:
                    review += 1
                continue
            if re.sub(r'\s+', '', na) == re.sub(r'\s+', '', oa):
                same += 1
                continue
            upd.append((na[:800], (n.get('analysis') or '')[:1500], 1 if n.get('has_answer') else 0, o['id']))
            hit += 1
        if upd:
            db.executemany("update questions set answer=?, analysis=?, has_answer=? where id=?", upd)
            db.commit()
        return (rid, hit, same, review, '')
    except Exception as e:
        return (rid, 0, 0, 0, str(e)[:100])
    finally:
        db.close()


def main():
    run = '--run' in sys.argv
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    w = int(arg('--w', '4'))
    limit = int(arg('--limit', '0'))

    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    ids = [r[0] for r in db.execute(
        "select id from resources where stage='小学' and subject='数学' "
        "and parse_status='parsed' and question_count>=3 order by id")]
    db.close()
    # dry 与 run 各记各的续跑文件，别让 dry 的结果把正式跑跳过去
    done_path = DONE if run else DONE.replace('.jsonl', '_dry.jsonl')
    done = set()
    if os.path.exists(done_path):
        for line in open(done_path, encoding='utf-8'):
            try: done.add(json.loads(line)['id'])
            except Exception: pass
    todo = [i for i in ids if i not in done]
    if limit: todo = todo[:limit]
    print('%s：候选 %d 卷，待跑 %d，%d 并发' % ('RUN' if run else 'DRY', len(ids), len(todo), w), flush=True)
    if not run:
        print('（dry 模式：只统计，不写库）')

    t0 = time.time(); H = S = R = 0; errs = {}
    refile = open(done_path, 'a', encoding='utf-8')
    rev = []
    with ThreadPoolExecutor(w) as ex:
        futs = {ex.submit(work, i): i for i in todo}
        for n, fu in enumerate(as_completed(futs), 1):
            rid, hit, same, review, err = fu.result()
            H += hit; S += same; R += review
            if err: errs[err] = errs.get(err, 0) + 1
            refile.write(json.dumps({'id': rid, 'hit': hit, 'same': same, 'review': review, 'err': err},
                                    ensure_ascii=False) + '\n'); refile.flush()
            if review: rev.append({'id': rid, 'n': review})
            if n % 200 == 0 or n == len(todo):
                el = time.time() - t0
                print('[%d/%d] %.1f 卷/分 已用 %.1f 分 剩约 %.1f 分 | 覆盖 %d 相同 %d 待复核 %d'
                      % (n, len(todo), n / el * 60, el / 60, (len(todo) - n) / (n / el) / 60, H, S, R), flush=True)
    refile.close()
    if rev:
        json.dump(rev, open(REVIEW, 'w', encoding='utf-8'), ensure_ascii=False)
    print('完成，用时 %.1f 分 | 覆盖 %d 题 | 相同 %d 题 | 待复核 %d 题'
          % ((time.time() - t0) / 60, H, S, R))
    if errs:
        print('异常：', errs)


if __name__ == '__main__':
    main()
