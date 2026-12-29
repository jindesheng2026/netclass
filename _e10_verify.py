# -*- coding: utf-8 -*-
"""回原卷核对：答案符号/裸数与所在板块是否匹配（只读）
判法：在卷内找到题干开头，往前溯最近的一级标题；标题含「判断」→ 判断题，符号答案合法；
      否则 → 答案错配。找不到题干 → 记 notfound，不计入结论。
"""
import json
import os
import re
import sys
import sqlite3

sys.path.insert(0, '.')
import config

HEAD = re.compile(r'(^|\n)\s*(?:[一二三四五六七八九十]+\s*[、.．]|[（(]\s*[一二三四五六七八九十]+\s*[）)]|第[一二三四五六七八九十]+[部大题])[^\n]{0,24}')


def doc_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == '.docx':
            import docx
            d = docx.Document(path)
            parts = [p.text for p in d.paragraphs]
            for t in d.tables:
                for row in t.rows:
                    parts.append(' | '.join(c.text for c in row.cells))
            return '\n'.join(parts)
        if ext == '.pdf':
            import fitz
            doc = fitz.open(path)
            out = []
            for pg in doc:
                out.append(pg.get_text())
            doc.close()
            return '\n'.join(out)
    except Exception:
        return ''
    return ''


def board(text, stem):
    key = re.sub(r'[\s\W_]+', '', (stem or '')[:14])
    if not key:
        return None, 'empty'
    flat = re.sub(r'[\s\W_]+', '', text)
    if key not in flat:
        return None, 'notfound'
    idx = flat.index(key)
    # 回到原文位置：按比例近似 —— 用原文扫描同一 key 的宽松版本
    loose = re.escape(key[:8])
    m = re.search(loose.replace(r'\ ', ''), text.replace(' ', ''))
    # 直接在原文里找前 8 个字符的宽松匹配（去空格）
    norm_pos = idx
    # 逐字符累积原文位置
    pos, cnt = 0, 0
    for ch in text:
        if re.match(r'[\s\W_]', ch):
            pos += 1
            continue
        if cnt >= norm_pos:
            break
        cnt += 1
        pos += 1
    seg = text[max(0, pos - 500):pos]
    hs = HEAD.findall(seg)
    if not hs:
        return None, 'nohead'
    h = [x.strip() for x in hs][-1]
    return h, ('judge' if '判断' in h else 'other')


def main():
    data = json.load(open(r'data\export\答案错配_20261215.json', encoding='utf-8'))
    c = sqlite3.connect(config.DB_PATH, timeout=30)
    c.execute('PRAGMA busy_timeout=900000')
    paths = {r[0]: r[1] for r in c.execute('SELECT id,path FROM resources')}
    c.close()

    cache, want = {}, {}
    for cls in ('c1', 'c2'):
        for qid, rid, seq, stem, ans in data[cls]:
            want.setdefault(rid, []).append((cls, qid, seq, stem, ans))

    tally = {'c1': {'judge': 0, 'other': 0, 'notfound': 0, 'nohead': 0, 'empty': 0},
             'c2': {'judge': 0, 'other': 0, 'notfound': 0, 'nohead': 0, 'empty': 0}}
    hits = {'c1': [], 'c2': []}
    done = 0
    for rid, items in want.items():
        p = paths.get(rid) or ''
        if not os.path.exists(p):
            for cls, qid, seq, stem, ans in items:
                tally[cls]['notfound'] += 1
            continue
        if rid not in cache:
            cache[rid] = doc_text(p)
        text = cache[rid]
        done += 1
        if done % 20 == 0:
            print('  已读 %d 卷…' % done, flush=True)
        if not text:
            for cls, qid, seq, stem, ans in items:
                tally[cls]['notfound'] += 1
            continue
        for cls, qid, seq, stem, ans in items:
            h, kind = board(text, stem)
            tally[cls][kind] += 1
            if kind in ('other',):
                hits[cls].append({'qid': qid, 'rid': rid, 'seq': seq, 'head': h,
                                  'stem': stem[:90], 'ans': ans})

    for cls in ('c1', 'c2'):
        print('\n== %s 核对结果：' % cls, tally[cls])
        for h in hits[cls][:10]:
            print('  #%s 卷%s seq%s 板块=%s' % (h['qid'], h['rid'], h['seq'], h['head']))
            print('     答案=%s 题干=%s' % (repr(h['ans'])[:30], h['stem'][:70]))
    json.dump(hits, open(r'data\export\答案错配_核对_20261215.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n明细已写 data\\export\\答案错配_核对_20261215.json')


if __name__ == '__main__':
    main()
