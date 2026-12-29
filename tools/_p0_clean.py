# -*- coding: utf-8 -*-
"""清掉「图框在 cropbox 外」的 p 图引用（这些图重裁只能得空白）

用法：python tools\_p0_clean.py dry|run
"""
import sys, os, re, json, sqlite3, time

APP = r"E:\jin\netclass"
MEDIA = os.path.join(APP, "data", "media")
BAK = os.path.join(APP, "data", "backup")
VOLS = [13144, 13219, 13233, 13251, 13105, 17648, 17786, 51553, 51550]
IMG_RE = re.compile(r'[ \t]*【IMG:([^】]+)】[ \t]*')


def main():
    dry = (len(sys.argv) < 2 or sys.argv[1] != 'run')
    con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
    con.row_factory = sqlite3.Row
    plan = []
    for rid in VOLS:
        md = os.path.join(MEDIA, str(rid))
        if not os.path.isdir(md):
            continue
        zeros = sorted(f for f in os.listdir(md) if f.lower().endswith('.png')
                       and os.path.getsize(os.path.join(md, f)) == 0)
        if not zeros:
            continue
        print("=" * 74)
        print("卷 %s 空图 %d 张" % (rid, len(zeros)))
        for fn in zeros:
            rows = con.execute("select id,seq,stem,images from questions where resource_id=? and images like ?",
                               (rid, '%' + fn + '%')).fetchall()
            if not rows:
                print("   %-24s 未被任何题引用" % fn)
                continue
            for q in rows:
                print("   %-24s -> #%s seq%s" % (fn, q['id'], q['seq']))
                plan.append((q['id'], fn))
    # 汇总每题要删的文件
    per = {}
    for qid, fn in plan:
        per.setdefault(qid, []).append(fn)
    print("\n受影响题 %d 道 / 引用 %d 条" % (len(per), len(plan)))
    if dry:
        con.close()
        print("DRY 未写库")
        return
    ts = time.strftime('%Y%m%d_%H%M%S')
    bp = os.path.join(BAK, '_p0_clean_%s.jsonl' % ts)
    n = 0
    with open(bp, 'w', encoding='utf-8') as f:
        for qid, fns in per.items():
            q = con.execute("select id,stem,images,cond_bad from questions where id=?", (qid,)).fetchone()
            f.write(json.dumps(dict(q), ensure_ascii=False) + '\n')
            stem = q['stem'] or ''
            for fn in fns:
                stem = re.sub(r'[ \t]*【IMG:%s】[ \t]*' % re.escape(fn), '', stem)
            left = IMG_RE.findall(stem)
            con.execute("update questions set stem=?, images=?, cond_bad=?, cond_reason=? where id=?",
                        (stem, json.dumps(left, ensure_ascii=False),
                         1 if ('如图' in stem and not left) else 0,
                         '图框在页面可见区外，无图可切' if ('如图' in stem and not left) else None,
                         qid))
            n += 1
    con.commit()
    con.close()
    print("已更新 %d 题，备份 %s" % (n, bp))


if __name__ == '__main__':
    main()
