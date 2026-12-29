# -*- coding: utf-8 -*-
"""题库全量体检：把历次修过的毛病都做成判据，一次跑全库，出汇总 + 明细。

用法：
    python tools/audit.py            # 全库体检，写 data/题库体检_汇总.md 与 data/题库体检_明细.csv
    python tools/audit.py --limit 50000

判据与《解析规则.md》的条款号对应，新增毛病时先在这里加一条，再补规则条款。
"""
import csv
import json
import os
import re
import sqlite3
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH  # noqa: E402

RE_PAGE = re.compile(r'第\s*\d+\s*页|（共\s*\d+\s*页）|数学试题|页眉|绝密★')
RE_HEADER = re.compile(r'^第\s*[ⅠⅡI]{1,2}\s*卷|本大题共\s*\d+\s*小?题|选择题（本大题|注意事项：')
RE_FRAG = re.compile(r'（\s*）\s*\n?\s*[－\-−]?\d|\(\s*\)\s*\n\s*\d')
RE_WM = re.compile(r'学科网|ZXXK|版权所有|作业帮|百度文库|菁优网|21世纪教育')
RE_ANS_HEAD = re.compile(r'^[\s【]*(【详解】|【解答】|【分析】|【点睛】|原式=|【答案】)')
RE_ANS_ANY = re.compile(r'【详解】|【解答】|【点睛】')
RE_EMPTY_BRACKET = re.compile(r'^\s*[（(]\s*[）)]\s*$')
RE_OPT_LETTER = [re.compile(x + r'\s*[\.、．]') for x in 'ABCD']
RE_STUB_ANS = re.compile(r'^[（(]\s*\d+\s*[）)]\s*$|^$')

IMG_RE = re.compile(r'【(?:IMG|FIG)[^】]*:([^】]+)】')

CHECKS = []


def check(key, name, rule, desc):
    def deco(fn):
        CHECKS.append({'key': key, 'name': name, 'rule': rule, 'desc': desc, 'fn': fn})
        return fn
    return deco


def _plain(stem):
    """去掉图片标记后的纯文字"""
    return IMG_RE.sub('', stem or '').strip()


@check('stem_is_analysis', '题干本身就是解析', '17b', '答案解析被当题目，整段解答落在 stem')
def _c1(r):
    s = (r['stem'] or '').strip()
    return bool(RE_ANS_HEAD.match(s)) or ('【答案】' in s[:40])


@check('stem_has_answer', '题干里串进答案/解析残片', '24e',
       '题干中后段出现【详解】/【解答】/【点睛】，或末尾挂着「答案：xx」')
def _c2(r):
    s = r['stem'] or ''
    if _c1(r) or '答题卡' in s:
        return False
    return bool(RE_ANS_ANY.search(s)) or '答案：' in s[-30:]


@check('page_mark', '题干带页眉页脚', '27', '「数学试题 第X页（共Y页）」等页码行漏进题干')
def _c3(r):
    return bool(RE_PAGE.search(r['stem'] or ''))


@check('paper_header', '题干带卷首说明', '27', '「第Ⅰ卷」「本大题共X小题」「注意事项」等卷头')
def _c4(r):
    return bool(RE_HEADER.search((r['stem'] or '').strip()))


@check('empty_stem', '空题干', '24d', '去掉图片标记后没有任何文字')
def _c5(r):
    s = _plain(r['stem'])
    return len(s) < 3 or bool(RE_EMPTY_BRACKET.match(s))


@check('only_image', '只有图片没有文字', '24d', '题干只剩【IMG】标记')
def _c6(r):
    s = (r['stem'] or '').strip()
    return bool(s) and not _plain(s)


@check('fig_missing', '说如图但没有图', '9a', '题干写「如图」而 images 为空、且无图片标记')
def _c7(r):
    s = (r['stem'] or '')
    if '如图' not in s and '下图' not in s and '图中' not in s:
        return False
    try:
        imgs = json.loads(r['images'] or '[]')
    except Exception:
        imgs = []
    return not imgs and not IMG_RE.search(s)


@check('formula_frag', '公式碎片/分式断行', '24l', '「（）」后直接跟数字，或分子分母被拆成两行')
def _c8(r):
    return bool(RE_FRAG.search(r['stem'] or ''))


@check('choice_lt4', '选择题选项不足 4 个', '16', '选项数 1–3，多为切题吞掉 D 或题型误判')
def _c9(r):
    if r['qtype'] not in ('choice', 'multi'):
        return False
    try:
        return len(json.loads(r['options'] or '[]')) < 4
    except Exception:
        return True


@check('answer_out', '答案字母超出选项范围', '16', '选项只有 3 个却答 D，学生答对也会被判错')
def _c10(r):
    if r['qtype'] not in ('choice', 'multi'):
        return False
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        return False
    a = (r['answer'] or '').strip().upper()[:1]
    return bool(a) and a.isalpha() and len(opts) >= 1 and a > chr(64 + len(opts))


@check('fill_with_opts', '选择题被判成填空', '24n', 'qtype=fill 但题干里同时出现 A.~D.，选项挤在题干末尾')
def _c11(r):
    if r['qtype'] != 'fill':
        return False
    s = r['stem'] or ''
    return all(p.search(s) for p in RE_OPT_LETTER)


@check('answer_missing', '没有答案', '16', 'has_answer=0')
def _c12(r):
    return not r['has_answer']


@check('answer_stub', '答案残片', '16', '解答题答案只剩「（1）」「（2）」这类标号')
def _c13(r):
    if r['qtype'] != 'solve':
        return False
    a = (r['answer'] or '').strip()
    return bool(a) and bool(RE_STUB_ANS.match(a))


@check('watermark_text', '题干带来源水印文字', '24m', '「学科网」「作业帮」「版权所有」等混进题干')
def _c14(r):
    return bool(RE_WM.search(r['stem'] or ''))


@check('blank_option', '选项是空的', '16', '选项字符串为空或只有标点')
def _c15(r):
    if r['qtype'] not in ('choice', 'multi'):
        return False
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        return False
    return any(not (o or '').strip(' \t\r\n　.、') for o in opts)


@check('heavy_blank', '题干夹大量空白/断行', '24d', '连续 5 个以上空格或空行 10 个以上，多为打散')
def _c16(r):
    s = r['stem'] or ''
    return '     ' in s or s.count('\n') >= 10


@check('ad_text', '题干带推广/广告文字', '24q',
       '「扫码下方二维码」「加入…群」「微信号：」「五星好评」「免费领取…教辅」等推广话术（题目正常提到的扫码付款不算）')
def _c17(r):
    s = r['stem'] or ''
    return bool(re.search(r'扫码下方二维码|加入[\u4e00-\u9fa5]{0,6}(升学|交流|学习|资料)群|微信号\s*[:：]|'
                          r'五星好评|免费领取[^\n]{0,10}(教辅|资料)|教辅合集', s))


def main():
    limit = None
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])

    t0 = time.time()
    conn = sqlite3.connect(DB_PATH, timeout=60)
    conn.row_factory = sqlite3.Row
    sql = """SELECT q.id, q.resource_id, q.seq, q.qtype, q.stem, q.options, q.answer,
                    q.analysis, q.images, q.has_answer, q.opts_bad, q.cond_bad,
                    r.name rname, r.stage, r.grade, r.subject
             FROM questions q JOIN resources r ON q.resource_id = r.id
             WHERE r.dup_of IS NULL
             ORDER BY q.id"""
    if limit:
        sql += ' LIMIT %d' % limit
    cur = conn.execute(sql)

    cnt = {c['key']: 0 for c in CHECKS}
    samples = {c['key']: [] for c in CHECKS}
    total = 0
    out_csv = os.path.join(os.path.dirname(DB_PATH), '题库体检_明细.csv')
    f = open(out_csv, 'w', encoding='utf-8-sig', newline='')
    w = csv.writer(f)
    w.writerow(['检查项', '规则', '题ID', '卷ID', '学段', '年级', '学科', '卷名', '题干前80字'])

    while True:
        rows = cur.fetchmany(4000)
        if not rows:
            break
        for r in rows:
            total += 1
            d = dict(r)
            for c in CHECKS:
                try:
                    hit = c['fn'](d)
                except Exception:
                    hit = False
                if not hit:
                    continue
                cnt[c['key']] += 1
                if len(samples[c['key']]) < 5:
                    samples[c['key']].append((d['id'], (d['stem'] or '')[:80].replace('\n', ' ')))
                if cnt[c['key']] <= 3000:
                    w.writerow([c['name'], c['rule'], d['id'], d['resource_id'],
                                d['stage'], d['grade'], d['subject'], d['rname'],
                                (d['stem'] or '')[:80].replace('\n', ' ')])
    f.close()
    conn.close()

    lines = ['# 题库全量体检\n', '扫描 %d 题（dup_of IS NULL），耗时 %.1f 分钟\n' % (total, (time.time() - t0) / 60),
             '| 检查项 | 规则 | 命中 | 占比 |', '| --- | --- | --- | --- |']
    for c in CHECKS:
        n = cnt[c['key']]
        lines.append('| %s | %s | %s | %.2f%% |' % (c['name'], c['rule'], format(n, ','), 100.0 * n / max(1, total)))
    lines.append('')
    for c in CHECKS:
        if not cnt[c['key']]:
            continue
        lines.append('**%s**（%s，%d 条）：%s' % (c['name'], c['rule'], cnt[c['key']], c['desc']))
        for qid, st in samples[c['key']]:
            lines.append('- `#%d` %s' % (qid, st))
        lines.append('')
    report = '\n'.join(lines)
    with open(os.path.join(os.path.dirname(DB_PATH), '题库体检_汇总.md'), 'w', encoding='utf-8') as fh:
        fh.write(report)
    print(report)
    print('\n明细：%s' % out_csv)


if __name__ == '__main__':
    main()
