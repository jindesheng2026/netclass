"""度数符号 ° 被抽成字母 o 的归一（∠ABC=90o → ∠ABC=90°）。

只处理数学/物理；只在匹配位置附近出现 ∠ / 角 / 度 语境时替换，避免误改英文题与化学位次。
选项单独判定：整体就是 "100o" 这种纯数字+o 才算度数。

用法：python tools/fix_deg_o.py [--run]
默认干跑，--run 写库并落明细 CSV（可按 id 回滚）。
"""
import os
import re
import sys
import csv
import json
import sqlite3

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa

DB = config.DB_PATH
OUT = os.path.join(config.DATA_DIR, 'export', '度符号归一_明细_20261205.csv')
OPT_PURE = re.compile(r'^\s*(-?\d+(?:\.\d+)?)\s*[oO]\s*$')
CTX = re.compile(r'(?<![A-Za-z0-9_.])(\d{1,3}(?:\.\d+)?)\s*[oO](?![A-Za-z0-9])')


def near_angle(s, pos, strict=False):
    back = s[max(0, pos - (6 if strict else 15)):pos]
    if strict:
        return '∠' in back
    return ('∠' in back) or ('角' in back) or ('度' in s[max(0, pos - 6):pos])


def fix_text(s, subject, strict=False):
    if not s:
        return s, 0
    n = 0

    def rep(m):
        nonlocal n
        if not near_angle(s, m.start(), strict):
            return m.group(0)
        tail = s[m.end():m.end() + 1]
        if tail in ('：', ':', '^', '·', '_', '=', '/', ')'):
            return m.group(0)
        n += 1
        return m.group(1) + '°'

    out = CTX.sub(rep, s)
    return out, n


def main():
    run = '--run' in sys.argv
    conn = sqlite3.connect(DB, timeout=180)
    conn.text_factory = str
    cur = conn.cursor()
    rows = cur.execute("""SELECT q.id,q.resource_id,r.name,r.subject,q.stem,q.options,q.analysis
                          FROM questions q JOIN resources r ON r.id=q.resource_id
                          WHERE r.subject IN ('数学','物理') AND q.pickable=1""").fetchall()
    changes = []
    for qid, rid, name, subject, stem, opts, ana in rows:
        o = []
        try:
            o = json.loads(opts or '[]')
        except Exception:
            pass
        new_o = list(o)
        hit_opt = 0
        for i, x in enumerate(new_o):
            m = OPT_PURE.match(x or '')
            if m:
                new_o[i] = m.group(1) + '°'
                hit_opt += 1
        new_stem, n_stem = fix_text(stem, subject)
        new_ana, n_ana = fix_text(ana, subject, strict=True)
        if hit_opt or n_stem or n_ana:
            changes.append((qid, rid, name, subject,
                            json.dumps(o, ensure_ascii=False), json.dumps(new_o, ensure_ascii=False),
                            n_stem, n_ana, hit_opt))
    tot_opt = sum(c[8] for c in changes)
    tot_stem = sum(c[6] for c in changes)
    tot_ana = sum(c[7] for c in changes)
    print('命中题 %d（选项 %d 处 / 题干 %d 处 / 解析 %d 处）' % (len(changes), tot_opt, tot_stem, tot_ana))
    for c in changes[:8]:
        print('  ', c[0], c[3], '| 选项', c[4][:50], '->', c[5][:50], '| 题干 %d 解析 %d' % (c[6], c[7]))
    if not run:
        print('干跑结束，加 --run 写库')
        return
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '卷名', '学科', '原选项', '新选项', '题干改动数', '解析改动数', '选项改动数'])
        w.writerows(changes)
    for qid, rid, name, subject, oldo, newo, ns, na, no in changes:
        if no:
            cur.execute('UPDATE questions SET options=? WHERE id=?', (newo, qid))
        if ns or na:
            st, an = cur.execute('SELECT stem,analysis FROM questions WHERE id=?', (qid,)).fetchone()
            ns2, _ = fix_text(st, subject)
            na2, _ = fix_text(an, subject)
            cur.execute('UPDATE questions SET stem=?, analysis=? WHERE id=?', (ns2, na2, qid))
    conn.commit()
    print('已写库 %d 题 -> %s' % (len(changes), OUT))


if __name__ == '__main__':
    main()
