# -*- coding: utf-8 -*-
"""答案字段里塞了解析 → 拆开：answer 只留结论，解析部分进 analysis

解析流程中调用 ans_split.apply(q)；也可 CLI 修库：
  python ans_split.py dry        python ans_split.py run
"""
import os, re, sys, json, sqlite3, gzip, time

APP = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(APP, 'data', 'app.db')
MARK = re.compile(r'【(解析|分析|点评|详解|点睛|答案|考点|解答|小问详解)】')


def apply(q):
    a = str(q.get('answer') or '').strip()
    if not a:
        return False
    m = MARK.search(a)
    if not m:
        # 选择题答案后面直接跟解析文字（"C 句意：…" / "D 根据文章…"）：只留字母
        if q.get('qtype') in ('choice', 'multi'):
            mm = re.match(r'^([A-DＡ-Ｄ])\s*[．.、,，:：]?\s+(\S[\s\S]*)$', a)
            if mm and len(mm.group(2)) >= 4:
                old = str(q.get('analysis') or '').strip()
                q['answer'] = mm.group(1).replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D')
                q['analysis'] = (mm.group(2).strip() + ('\n' + old if old else '')).strip()
                q['has_answer'] = 1
                return True
        return False
    head, tail = a[:m.start()].strip(' 　:：,，;；'), a[m.start():].strip()
    if q.get('qtype') in ('choice', 'multi'):
        mm = re.match(r'^([A-DＡ-Ｄ])(?![A-Za-z])', head)
        if mm:
            head = mm.group(1).replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D')
        elif not re.match(r'^[A-D]$', head):
            return False
    elif not head:
        # 填空/解答：把【答案】后面的内容当结论
        m2 = re.search(r'【答案】\s*([^\n]{1,200})', tail)
        head = (m2.group(1).strip() if m2 else '')
        if not head:
            return False
    old = str(q.get('analysis') or '').strip()
    q['answer'] = head
    q['analysis'] = (tail + ('\n' + old if old else '')).strip()
    q['has_answer'] = 1 if head else 0
    return True


def main(mode='run'):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute("""select id, qtype, answer, analysis, has_answer from questions
        where answer like '%【解析】%' or answer like '%【分析】%' or answer like '%【点评】%'
           or answer like '%【详解】%' or answer like '%【点睛】%'
           or (qtype in ('choice','multi') and length(answer) > 2 and answer glob '[A-DＡ-Ｄ]*')""").fetchall()
    print('命中 %d 道' % len(rows))
    n = 0
    ts = time.strftime('%Y%m%d_%H%M%S')
    bp = os.path.join(APP, 'data', 'backup', '答案与解析分离_%s.jsonl.gz' % ts)
    with gzip.open(bp, 'wt', encoding='utf-8') as f:
        for r in rows:
            q = dict(r)
            if not apply(q):
                continue
            f.write(json.dumps(dict(r), ensure_ascii=False) + '\n')
            if mode == 'run':
                con.execute('update questions set answer=?, analysis=?, has_answer=? where id=?',
                            (q['answer'], q['analysis'], q['has_answer'], q['id']))
            n += 1
            if n <= 3:
                print('  #%d %s → 答案 %r' % (r['id'], r['qtype'], q['answer'][:40]))
    if mode == 'run':
        con.commit()
    print('%s %d 道；备份 %s' % ('已修' if mode == 'run' else '可修', n, bp))
    con.close()


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'run')
