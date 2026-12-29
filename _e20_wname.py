# -*- coding: utf-8 -*-
"""D413 存量清扫：答案里的 wmf/emf 图引用改成已转好的 png（只改引用名，不改内容）
默认 dry-run；--apply 落库前建单表备份 _d413_img_bak(qid, old_answer)
"""
import os, re, sys, json, time, sqlite3, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IMG = re.compile(r'【IMG:([^】]*)】')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')
    rows = conn.execute("SELECT id, resource_id, answer FROM questions WHERE answer LIKE '%【IMG:%' "
                        "AND (answer LIKE '%.wmf】%' OR answer LIKE '%.emf】%')").fetchall()
    plan, miss = [], 0
    for qid, rid, ans in rows:
        d = os.path.join('data', 'media', str(rid))
        changed = [False]

        def rep(m):
            fn = m.group(1)
            if fn.lower().endswith(('.wmf', '.emf')):
                base = os.path.splitext(fn)[0] + '.png'
                if os.path.exists(os.path.join(d, base)):
                    changed[0] = True
                    return '【IMG:%s】' % base
            return m.group(0)
        new = IMG.sub(rep, ans)
        if changed[0] and new != ans:
            plan.append((qid, rid, ans, new))
        elif not changed[0]:
            miss += 1
    print('候选 %d 题（涉及卷 %d）；png 不存在的题 %d（不动）'
          % (len(plan), len({p[1] for p in plan}), miss))
    for p in plan[:5]:
        print('  题%s 卷%s\n    旧=%r\n    新=%r' % (p[0], p[1], p[2][:60], p[3][:60]))
    ts = time.strftime('%Y%m%d_%H%M')
    if not a.apply:
        fp = os.path.join('data', 'export', 'wmf改png台账_dry_%s.json' % ts)
        json.dump([dict(qid=q, rid=r, old=o, new=n) for q, r, o, n in plan],
                  open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('(dry-run) 台账 →', fp)
        return
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS _d413_img_bak AS SELECT id, answer FROM questions WHERE 0')
    done = 0
    for qid, rid, old, new in plan:
        cur.execute('SELECT answer FROM questions WHERE id=?', (qid,))
        r = cur.fetchone()
        if not r or r[0] != old:
            continue
        cur.execute('INSERT INTO _d413_img_bak(id, answer) VALUES(?,?)', (qid, old))
        cur.execute('UPDATE questions SET answer=? WHERE id=?', (new, qid))
        done += 1
    conn.commit()
    fp = os.path.join('data', 'export', 'wmf改png台账_%s.json' % ts)
    json.dump([dict(qid=q, rid=r, old=o, new=n) for q, r, o, n in plan],
              open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('已写入 %d 题；台账 → %s' % (done, fp))


if __name__ == '__main__':
    main()
