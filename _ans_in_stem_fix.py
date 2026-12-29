# -*- coding: utf-8 -*-
"""题干里混着答案：三种形态分别处置。
 形态1 尾部粘着答案区标题行（"XX试卷参考答案"/"答案及评分标准"）-> 裁掉该行
 形态2 题干内出现答案标记（"答案："/"故答案为"/"故选"）-> 标记及其后正文搬到 answer（answer 空时），并从题干裁掉
 形态3 答案即题干（答案==题干 或 答案占题干>30%）-> 出池
用法: python _ans_in_stem_fix.py [--apply] [--preview N]
"""
import argparse, csv, json, re, sqlite3, sys

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干混答案处置台账_20261212.csv'

TAIL = re.compile(u'(参考答案|答案及评分标准|答案及评分细则|答案解析|答案及详解|答案与解析|答案及解析|答案|解析)'
                  u'\\s*[：:]?\\s*$')
BADTAIL = re.compile(u'？|\\?|的|多少|求|填')
INLINE = re.compile(u'(?:【\\s*(参考答案|答案及解析|答案与解析|正确答案|答案解析|答案|解析|详解)\\s*】'
                    u'|(?<![它其该此])(?:参考答案|正确答案|答案及解析|答案与解析|答案解析)\\s*[：:])')
FLAT = lambda x: re.sub(r'\s', '', x or '')


BLOCK = re.compile(u'(?:^|\\n)\\s*([^\\n]{0,45}?(?:参考答案|答案及评分标准|答案及评分细则|答案及解析|答案与解析|答案解析|答案及详解)\\s*(?:[：:]|[及与])?[^\\n]{0,20})\\s*$', re.M)


def plan(q):
    """返回 (kind, new_stem, new_answer, note, extra)"""
    s = (q['stem'] or '').rstrip()
    a = (q['answer'] or '').strip()
    ls = [x.strip() for x in s.split('\n') if x.strip()]
    fs, fa = FLAT(s), FLAT(a)
    # 形态3：答案即题干
    if fa and len(fa) >= 4 and (fa == fs or (len(fa) >= 6 and fa in fs and len(fa) / max(1, len(fs)) > 0.3)):
        return ('stem_is_ans', s, a, '答案即题干', '')
    # 形态1：尾部答案标题行
    if ls:
        last = ls[-1]
        if len(last) <= 60 and TAIL.search(last) and not BADTAIL.search(last):
            keep = '\n'.join(x for x in s.split('\n') if x.strip() and x.strip() != last).rstrip()
            if len(FLAT(keep)) >= 8:
                return ('tail_head', keep, a, '裁掉尾部答案标题：%s' % last[:30], '')
    # 形态1b：多行答案区卷头块（"XX试卷 / 参考答案 / 说明：..."）出现在题干中后段
    m2 = BLOCK.search(s)
    if m2 and len(FLAT(s[:m2.start()])) >= 8 and m2.start() > 0.3 * len(s):
        head = s[:m2.start()].rstrip()
        body = s[m2.end():].strip()
        if len(FLAT(head)) >= 8:
            na = a
            moved = '裁掉答案区卷头块'
            if not a and len(FLAT(body)) >= 4:
                na = body
                moved = '裁掉卷头块并把正文搬入答案'
            return ('block_head', head, na, moved + '：' + m2.group(1)[:28], body if moved.startswith('裁掉卷头块并把') else '')
    # 形态2：题内答案/解答标记
    m = INLINE.search(s)
    if m and m.start() >= 6:
        head = s[:m.start()].rstrip()
        body = s[m.end():].strip()
        if len(FLAT(head)) >= 6 and 0 < len(body) <= 300:
            na, moved = a, ''
            if not a:
                na = body.strip()
                moved = '搬入答案'
            elif len(FLAT(body)) >= 4:
                moved = '正文另存解析'
            if len(FLAT(na)) >= 1:
                return ('inline_mark', head, na, moved or '裁掉题内答案标记', body if moved == '正文另存解析' else '')
    return (None, s, a, '', '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--preview', type=int, default=0)
    args = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS _ans_stem_bak(id INTEGER PRIMARY KEY,stem TEXT,answer TEXT,pickable INTEGER)")
    kinds = {}
    ledger = []
    for q in c.execute("SELECT id,resource_id,seq,stem,answer,analysis,qtype FROM questions WHERE pickable=1"):
        k, ns, na, note, extra = plan(q)
        if not k:
            continue
        kinds[k] = kinds.get(k, 0) + 1
        ledger.append([q['id'], q['resource_id'], q['seq'], q['qtype'], k, note,
                       (q['stem'] or '')[:120], ns[:120], na[:80]])
        if args.preview and kinds.get('_shown', 0) < args.preview:
            kinds['_shown'] = kinds.get('_shown', 0) + 1
            print('=' * 74)
            print('[%s] q%s %s' % (k, q['id'], note))
            print('  题干尾部: %r' % (q['stem'] or '')[-120:])
            print('  裁后尾部: %r | 答案: %r' % (ns[-100:], na[:60]))
        if args.apply:
            # 先快照原值再改（顺序不能反，否则备份存的是改后值）
            c.execute('DELETE FROM _ans_stem_bak WHERE id=?', (q['id'],))
            c.execute('INSERT INTO _ans_stem_bak SELECT id,stem,answer,pickable FROM questions WHERE id=?', (q['id'],))
            an = q['analysis'] or ''
            if extra:
                an = (an + '\n' + extra).strip() if an else extra
            if k == 'stem_is_ans':
                # 答案字段里存的是题干文本（真答案丢了）：清空答案，题目保留（灰显待补）
                c.execute("UPDATE questions SET answer='', has_answer=0 WHERE id=?", (q['id'],))
            else:
                c.execute('UPDATE questions SET stem=?, answer=?, analysis=? WHERE id=?',
                          (ns, na, an, q['id']))
    if args.apply:
        c.commit()
        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题ID', '卷ID', 'seq', '题型', '形态', '说明', '原题干', '新题干', '答案'])
            w.writerows(ledger)
    print('\n统计:', {k: v for k, v in kinds.items() if k != '_shown'}, '合计', len(ledger))
    if args.apply:
        print('已写库，台账 ->', OUT)


main()
