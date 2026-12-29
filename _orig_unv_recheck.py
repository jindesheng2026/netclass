# -*- coding: utf-8 -*-
# orig_unverified 复核：不看 cov，改判「题干核心汉字串能否在原卷全文里命中」。
# cov 判据在本批上的失效原因（已目视确认）：
#   1) 题号锚定错（把试卷说明里的「2.」当第 2 题）；
#   2) 公式解码丢失（库里题干只剩「化简：（）．」，汉字 0~2，cov 必然 0）；
#   3) 公式与正文混排，diff 匹配失败，实际题面完全一致。
# 所以改为：题干去公式/图/空白/标点后的前 N 个汉字，在原卷同样归一化的全文里 substring 命中即「对得上」。
# 用法：python _orig_unv_recheck.py [--limit 120]
import os, re, sys, sqlite3, collections, argparse

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

DB = os.path.join(ROOT, 'data', 'app.db')
MEDIA = os.path.join(ROOT, 'data', 'media')
HAN = re.compile(u'[\u4e00-\u9fa5]+')
SQL = ("SELECT f.qid,f.rid,f.detail,q.stem,q.qtype,r.name,r.path "
       "FROM quality_flags f JOIN questions q ON q.id=f.qid "
       "LEFT JOIN resources r ON r.id=f.rid "
       "WHERE f.flag='orig_unverified' ORDER BY f.rid, f.qid")


def flat(s):
    s = re.sub(u'【IMG:[^】]*】', ' ', s or '')
    s = re.sub(u'\\(\\s*\\d+\\s*分\\s*\\)', ' ', s)
    return ''.join(HAN.findall(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=120)
    ap.add_argument('--pervol', type=int, default=3)
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    rows = c.execute(SQL).fetchall()
    per = collections.Counter()
    picked = []
    for r in rows:
        if per[r['rid']] >= a.pervol:
            continue
        per[r['rid']] += 1
        picked.append(r)
        if len(picked) >= a.limit:
            break
    print(u'抽样 %d 条，涉及 %d 卷' % (len(picked), len(per)))
    cache = {}
    stat = collections.Counter()
    detail = []
    for r in picked:
        rid = r['rid']
        if rid not in cache:
            md = os.path.join(MEDIA, str(rid))
            os.makedirs(md, exist_ok=True)
            try:
                lines = textkit.extract_text_lines(r['path'], md, 'rc%d' % rid)[0]
                cache[rid] = ('ok', flat(' '.join(x for x in lines if x and x.strip())))
            except Exception as e:
                cache[rid] = ('fail', str(e)[:40])
        st, src = cache[rid]
        if st != 'ok':
            stat['卷抽取失败'] += 1
            continue
        core = flat(r['stem'])
        if len(core) < 4:
            stat['非文本题(汉字<4)'] += 1
            detail.append((r['qid'], rid, 'no_text', core, (r['stem'] or '')[:40]))
            continue
        probe = core[:16]
        if probe in src:
            stat['对得上'] += 1
            detail.append((r['qid'], rid, 'ok', probe, (r['stem'] or '')[:40]))
        else:
            stat['疑似真错位'] += 1
            detail.append((r['qid'], rid, 'miss', probe, (r['stem'] or '')[:40]))
    print(u'判定:', dict(stat))
    print(u'可回购比例: %.1f%%' % (100.0 * stat['对得上'] / max(1, len(picked))))
    for x in detail[:14]:
        print(u'  %s q%s 卷%s %r | %r' % (x[2], x[0], x[1], x[3][:24], x[4]))


if __name__ == '__main__':
    main()
