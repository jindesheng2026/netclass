# -*- coding: utf-8 -*-
"""从原卷「参考答案」页按题号取答案，写回该卷的题

适用：PDF 卷末尾带「参考答案」，每题以「1.（2分）【答案】…【解析】…【点评】…」形式排布。
用法：python fill_ans_by_seq.py 19043 [19044 ...]
"""
import os, re, sys, json, sqlite3, gzip, time
APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP)
import pymupdf, db as dbmod

DB = os.path.join(APP, 'data', 'app.db')
BLOCK = re.compile(r'(?m)^\s*(\d{1,2})\s*[．.]\s*[（(]\s*\d+\s*分\s*[）)]')
NOISE = re.compile(r'作业帮教育科技[^\n]*\n|物理试题 第\d+页（共\d+页）|第\d+页（共\d+页）')


def pages_text(path):
    doc = pymupdf.open(path)
    out = []
    for p in doc:
        out.append(p.get_text())
    return '\n'.join(out)


def split_blocks(txt):
    """返回 {题号: (答案, 解析)}"""
    i = txt.find('参考答案')
    if i < 0:
        return {}
    body = NOISE.sub('', txt[i:])
    marks = list(BLOCK.finditer(body))
    res = {}
    for k, m in enumerate(marks):
        no = int(m.group(1))
        end = marks[k + 1].start() if k + 1 < len(marks) else len(body)
        seg = body[m.end():end]
        a = seg.find('【答案】')
        if a < 0:
            continue
        seg2 = seg[a + 4:]
        cut = len(seg2)
        for mk in ('【解析】', '【点评】', '【分析】', '【点睛】'):
            j = seg2.find(mk)
            if 0 <= j < cut:
                cut = j
        ans = seg2[:cut].strip()
        jx = ''
        k1 = seg2.find('【解析】')
        if k1 >= 0:
            rest = seg2[k1 + 4:]
            for mk in ('【点评】', '【点睛】'):
                j2 = rest.find(mk)
                if j2 >= 0:
                    rest = rest[:j2]
            jx = rest.strip()
        # 「故答案为：…」单独抽出来当答案，前面的推导进解析
        m2 = re.search(r'故答案为[:：]', ans)
        if m2 and m2.start() > 0:
            jx = (ans[:m2.start()].strip() + '\n' + jx).strip()
            ans = ans[m2.end():].strip()
        ans = re.sub(r'\s*\n\s*', '\n', ans).strip()
        if no not in res:
            res[no] = (ans, jx)
    return res


def run(rid):
    row = dbmod.q1('select id,name,path,ext from resources where id=?', (rid,))
    if not row or row['ext'] != '.pdf':
        print('跳过', rid); return
    txt = pages_text(row['path'])
    blk = split_blocks(txt)
    print('rid %d 解析到答案 %d 条' % (rid, len(blk)))
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    qs = con.execute('select id,seq,qtype,answer,analysis from questions where resource_id=? order by seq', (rid,)).fetchall()
    ts = time.strftime('%Y%m%d_%H%M%S')
    bp = os.path.join(APP, 'data', 'backup', '按题号取答案_%d_%s.jsonl.gz' % (rid, ts))
    with gzip.open(bp, 'wt', encoding='utf-8') as f:
        for q in qs:
            f.write(json.dumps(dict(q), ensure_ascii=False) + '\n')
    n = 0
    for q in qs:
        got = blk.get(q['seq'])
        if not got:
            continue
        ans, jx = got
        if not ans:
            continue
        con.execute('update questions set answer=?, analysis=?, has_answer=1 where id=?',
                    (ans, jx or (q['analysis'] or ''), q['id']))
        n += 1
        if q['seq'] >= 16:
            print('  第%d题 #%d 答案: %s' % (q['seq'], q['id'], ans.replace('\n', ' / ')[:90]))
    con.commit()
    con.close()
    print('写回 %d 道；备份 %s' % (n, bp))


if __name__ == '__main__':
    for rid in sys.argv[1:]:
        run(int(rid))
