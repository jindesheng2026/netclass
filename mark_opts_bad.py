"""标记“选项类坏题”：不删题，只打标记 opts_bad=1
被标记的题：不进自动组卷/练习，交卷时不计分（转人工）
用法：python mark_opts_bad.py [dry|run]
"""
import json
import re
import sys
import time

import db

BAD_HEAD = re.compile(
    r'[一二三四五六七八九十]\s*[、．.]\s*(仔细\s*)?'
    r'(判一判|选一选|填一填|算一算|画一画|想一想|连一连|做一做|单项选择|多项选择|选择|判断|填空|'
    r'计算|解答|实验|阅读|作文|综合|简答|作图|解比例|读数|写数|应用题|操作题|解决问题|操作)')
MULTI_HEAD = re.compile(r'[（(]\s*共\s*\d+\s*[小]?题')
OPTLBL = re.compile(r'(^|\s)[ABCD][．.、]')
NEXT_Q = re.compile(r'(?<=[^\d\s])[\s\u3000]+\d{1,2}\s*[．.]\s*(?=[^\d\s])')
ANS_TAIL = re.compile(r'参考\s*答案|答案与解析|【答案】|【解析】|阅卷人|题\s*[。.]?\s*[（(]\s*\d+\s*分')
PUNCT = re.compile(r'[\s，,。．.、；;：:！!？?（）()【】\[\]“”"\'‘’…—\-_|]+')


def letters(ans):
    return re.sub(r'[^A-Ha-h]', '', ans or '')


def bare(o):
    return re.sub(r'【IMG:[^】]*】', '', o or '').strip()


def check(q):
    try:
        opts = json.loads(q['options'])
    except Exception:
        return None
    if not isinstance(opts, list) or not opts:
        return None
    texts = [(o or '') for o in opts]
    joined = ' '.join(bare(o) for o in texts)
    eff = [t for t in texts if PUNCT.sub('', t)]
    bares = [b for b in (bare(o) for o in texts) if b]
    L = letters(q['answer'])
    reasons = []
    if L and max(ord(c.upper()) - 65 for c in L) >= len(opts):
        reasons.append('越界')
    if (BAD_HEAD.search(joined) or MULTI_HEAD.search(joined)
            or len(OPTLBL.findall(joined)) >= 2
            or any(NEXT_Q.search(t) or ANS_TAIL.search(t) for t in texts)):
        reasons.append('串题')
    # 塌缩：去掉图片后什么都不剩，也没有图可用 —— 这样的选项等于没有
    if len(texts) >= 2 and not bares and not any('【IMG' in t for t in texts):
        reasons.append('塌缩')
    if any(not t.strip() for t in texts):
        reasons.append('空选项')
    if q['qtype'] == 'multi' and len(L) == 1:
        reasons.append('多选单答案')
    if len(opts) < 2:
        reasons.append('选项不足')
    # 选择题被判成填空题：选项行跨页没并进题块，整题成了 fill，A./B./C./D. 全挤在题干末尾
    # （#1255351「则OG的长度为()」后面跟着「B₄. 【FIG:…】」）。全库 4,055 道，见规则 24n
    if q.get('qtype') == 'fill':
        st = q.get('stem') or ''
        if all(re.search(x + r'\s*[\.、．]', st) for x in 'ABCD'):
            reasons.append('误判填空')
    return reasons


def ensure_col():
    cols = [r['name'] for r in db.qall('PRAGMA table_info(questions)')]
    if 'opts_bad' not in cols:
        db.execute('ALTER TABLE questions ADD COLUMN opts_bad INTEGER DEFAULT 0')
        print('已加列 opts_bad', flush=True)


def main(mode='dry'):
    ensure_col()
    t0 = time.time()
    rows = db.qall("SELECT id, qtype, stem, answer, options, has_answer FROM questions "
                   "WHERE (options IS NOT NULL AND options NOT IN ('', '[]')) "
                   "OR (qtype='fill' AND stem LIKE '%A.%' AND stem LIKE '%D.%')")
    print('待标记 %d 道' % len(rows), flush=True)
    hit, buf, shown = 0, [], 0
    for i, r in enumerate(rows, 1):
        rs = check(r)
        if not rs:
            continue
        hit += 1
        if shown < 8:
            shown += 1
            print('  %d %s / %s 选项%d' % (r['id'], '+'.join(rs), r['answer'], len(json.loads(r['options']))), flush=True)
        buf.append((1, r['id']))
        if len(buf) >= 800:
            if mode == 'run':
                with db.db() as conn:
                    conn.executemany('UPDATE questions SET opts_bad=? WHERE id=?', buf)
            buf = []
        if i % 50000 == 0:
            print('  进度 %d/%d，命中 %d，%.0f 秒' % (i, len(rows), hit, time.time() - t0), flush=True)
    if buf and mode == 'run':
        with db.db() as conn:
            conn.executemany('UPDATE questions SET opts_bad=? WHERE id=?', buf)
    print('%s：标记 %d 道坏选项题，%.0f 秒' % (mode, hit, time.time() - t0), flush=True)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
