# -*- coding: utf-8 -*-
"""D414：答案引用的公式图跨卷 → 把 png 补到本题所在卷的 media 目录，再改引用
背景：前端 app._media_name 只在 config.MEDIA_DIR/<本题 rid>/ 下找同名 png，
      而答案里的引用常常带别的卷前缀（p48928_006.wmf 出现在卷51572），必然裂图。
用法：python _e21_conv.py            # dry（只统计/试转，不写库不拷文件）
      python _e21_conv.py --apply
"""
import os, re, sys, json, time, shutil, sqlite3, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textkit

IMG = re.compile(r'【IMG:([^】]*)】')
MEDIA = os.path.join('data', 'media')
BAK = '_d413_img_bak'


def collect(conn):
    rows = conn.execute("SELECT id, resource_id, answer FROM questions "
                        "WHERE answer LIKE '%.wmf】%' OR answer LIKE '%.emf】%'").fetchall()
    jobs = {}   # (rid, pngname) -> wmfname
    for qid, rid, ans in rows:
        d = os.path.join(MEDIA, str(rid))
        for fn in IMG.findall(ans):
            if not fn.lower().endswith(('.wmf', '.emf')):
                continue
            base = os.path.splitext(fn)[0] + '.png'
            if os.path.exists(os.path.join(d, base)):
                continue
            jobs[(rid, base)] = fn
    return rows, jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')
    rows, jobs = collect(conn)
    print('需补图 %d 个文件，涉及 %d 卷' % (len(jobs), len({j[0] for j in jobs})))
    if a.limit:
        keys = sorted(jobs)[:a.limit]
        jobs = {k: jobs[k] for k in keys}

    copied = convd = fail = 0
    converted_dirs = set()
    t0 = time.time()
    for n, ((rid, base), fn) in enumerate(sorted(jobs.items()), 1):
        src_rid = None
        m = re.match(r'p(\d+)_', fn)
        if m:
            src_rid = m.group(1)
        cands = [os.path.join(MEDIA, str(rid), base)]
        if src_rid:
            cands.append(os.path.join(MEDIA, src_rid, base))
        dst = cands[0]
        src = next((c for c in cands if os.path.exists(c)), None)
        if not src:
            # 源卷只有 wmf：补转一次（同目录只转一次）
            for ridc in ([str(rid)] + ([src_rid] if src_rid else [])):
                dd = os.path.join(MEDIA, ridc)
                if ridc in converted_dirs or not os.path.isdir(dd):
                    continue
                src_try = os.path.join(dd, fn)
                if os.path.exists(src_try):
                    textkit.convert_wmf_to_png(dd)
                    converted_dirs.add(ridc)
                    convd += 1
                    break
            src = next((c for c in cands if os.path.exists(c)), None)
        if not src:
            fail += 1
            continue
        if a.apply and not os.path.exists(dst):
            try:
                shutil.copyfile(src, dst)
                copied += 1
            except Exception:
                fail += 1
                continue
        elif not a.apply:
            copied += 0
        if n % 200 == 0:
            print('处理 %d/%d  拷贝%d 补转目录%d 失败%d  %.0fs'
                  % (n, len(jobs), copied, convd, fail, time.time() - t0))
    print('文件层：可补 %d，补转目录 %d，失败 %d；拷贝写入 %d'
          % (len(jobs) - fail, convd, fail, copied))

    # 引用改名
    plan = []
    for qid, rid, ans in rows:
        d = os.path.join(MEDIA, str(rid))
        ch = [False]

        def rep(m2):
            fn = m2.group(1)
            if fn.lower().endswith(('.wmf', '.emf')):
                base = os.path.splitext(fn)[0] + '.png'
                p = os.path.join(d, base)
                if os.path.exists(p) or not a.apply:
                    if os.path.exists(p):
                        ch[0] = True
                        return '【IMG:%s】' % base
            return m2.group(0)
        new = IMG.sub(rep, ans)
        if ch[0] and new != ans:
            plan.append((qid, rid, ans, new))
    print('可改名 %d 题 / %d 卷' % (len(plan), len({p[1] for p in plan})))
    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', 'wmf补转台账_%s%s.json' % ('dry_' if not a.apply else '', ts))
    json.dump([dict(qid=q, rid=r, old=o, new=n) for q, r, o, n in plan],
              open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('台账 →', fp)
    if not a.apply:
        print('(dry-run，未拷文件、未写库)')
        return
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT id, answer FROM questions WHERE 0' % BAK)
    done = 0
    for qid, rid, old, new in plan:
        cur.execute('SELECT answer FROM questions WHERE id=?', (qid,))
        r = cur.fetchone()
        if not r or r[0] != old:
            continue
        cur.execute('INSERT INTO %s(id, answer) VALUES(?,?)' % BAK, (qid, old))
        cur.execute('UPDATE questions SET answer=? WHERE id=?', (new, qid))
        done += 1
    conn.commit()
    print('已改名落库 %d 题' % done)


if __name__ == '__main__':
    main()
