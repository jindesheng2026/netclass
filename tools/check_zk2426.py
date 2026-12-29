# -*- coding: utf-8 -*-
"""深圳中考 2024-2026 新卷：解析结果与原卷对照（规则 0-2）

用法: python tools/check_zk2426.py
输出: data/深圳中考2426_对照.csv + 控制台摘要
对照项：卷面题号序列 / 题量 / 空题干 / 图数 / 答案覆盖率
"""
import os, re, sys, csv, sqlite3

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)

DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', '深圳中考2426_对照.csv')
NUM = re.compile(r'^\s*(\d{1,3})\s*[．、.]\s*(?!\d)')


def source_nums(path, tmpdir):
    """从原卷抽出卷面题号（去重、保留首次出现的顺序）"""
    import textkit
    try:
        lines, _ = textkit.extract_text_lines(path, tmpdir, 'chk')
    except Exception as e:
        return None, '抽取失败:%s' % e
    seen, order = set(), []
    for ln in lines:
        m = NUM.match(ln)
        if not m:
            continue
        n = int(m.group(1))
        if 1 <= n <= 120 and n not in seen:
            seen.add(n); order.append(n)
    return order, ''


def main():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT id, name, path, ext, year, subject, question_count, answer_count, parse_status
        FROM resources
        WHERE sz_set='zhongkao' AND dup_of IS NULL AND year IN ('2024','2025','2026')
          AND parse_status NOT IN ('answer_only','merged','scanned')
        ORDER BY year DESC, name
    """).fetchall()

    tmpdir = os.path.join(ROOT, 'data', '_chk_tmp')
    os.makedirs(tmpdir, exist_ok=True)
    out, problems = [], []

    for r in rows:
        qs = conn.execute(
            'SELECT seq, stem, images FROM questions WHERE resource_id=? ORDER BY seq', (r['id'],)
        ).fetchall()
        seqs = [q['seq'] for q in qs]
        emp = sum(1 for q in qs if not (q['stem'] or '').strip())
        imgs = sum(1 for q in qs if (q['images'] or '').strip() not in ('', '[]', 'null'))
        nans = conn.execute(
            'SELECT COUNT(*) FROM questions WHERE resource_id=? AND COALESCE(answer,"")<>""', (r['id'],)
        ).fetchone()[0]

        snums, err = source_nums(r['path'], tmpdir)
        if snums is None:
            missing = extra = ''
            n_src = ''
            note = err
        else:
            sset, kset = set(snums), set(seqs)
            top = max(snums) if snums else 0
            missing = ','.join(str(x) for x in range(1, top + 1) if x not in kset)
            extra = ','.join(str(x) for x in sorted(kset - sset))
            n_src = len(snums)
            note = ''
            if missing or extra:
                note = '题号不一致'

        cov = (nans / len(qs) * 100) if qs else 0
        out.append({
            'id': r['id'], 'year': r['year'], 'subject': r['subject'], 'name': r['name'],
            'ext': r['ext'], 'status': r['parse_status'],
            'nq': len(qs), 'n_src': n_src, 'nans': nans, 'cov': round(cov, 1),
            'empty_stem': emp, 'with_img': imgs,
            'missing': missing, 'extra': extra, 'note': note,
        })
        if missing or extra or emp or (note and '失败' in note):
            problems.append(out[-1])

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)

    print('对照完成：%d 卷，异常 %d 卷，清单 %s' % (len(out), len(problems), OUT))
    print('%-8s %-6s %-5s %-5s %-5s %-6s %s' % ('id', '年份', '库内', '卷面', '有答', '覆盖%', '卷名'))
    for o in out:
        flag = '!' if (o['missing'] or o['extra'] or o['empty_stem']) else ' '
        print('%-2s%-7s %-6s %-5s %-5s %-5s %-6s %s' % (
            flag, o['id'], o['year'], o['nq'], o['n_src'], o['nans'], o['cov'],
            o['name'][:46] + ('  缺号:' + o['missing'] if o['missing'] else '') + ('  多号:' + o['extra'] if o['extra'] else '')))


if __name__ == '__main__':
    main()
