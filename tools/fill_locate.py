# -*- coding: utf-8 -*-
"""「教师版切题失败但文本完整」的补救：按题干指纹在教师版全文里定位切段。

背景：专题讲练类教师版是「【典例1】+【思路点拨】+【解题过程】」接「1．2．…」，
parser 只切出 1 题，后面 18 题的解析全被当成第 1 题的解析吞掉。
这里不修 parser（会影响全库重解析），改成只读的定位补丁：

  教师版全文去空白 → 库里每道题的题干前 16 字依次 find → 按位置切段
  → 段内从「【解题过程】/【详解】/【分析】/【思路点拨】」起算解析

用法：
  python tools/fill_locate.py dry [卷数]   只出清单，不写库
  python tools/fill_locate.py run          按清单写库（只写 answer/analysis/has_answer）

产出：data/定位补解析_清单.csv、data/定位补解析_汇总.md、data/_loc_full.json
备份：data/_loc_bak.json（写入前的原值）
"""
import csv
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db      # noqa: E402
import textkit  # noqa: E402

TMP = os.path.join(ROOT, 'data', '_loc_tmp')
ANA_MARKS = ('【解题过程】', '【详解】', '【分析】', '【解析】', '【思路点拨】', '【解答】')
ANS_MARKS = ('【答案】', '答案：', '答案:')


def anchors(s):
    """取题干/解析里的辨识锚点：字母串、非年份的数字、含字母的式子片段"""
    s = re.sub(r'【IMG[^】]*】', '', s or '')
    out = set()
    for m in re.findall(r'[A-Za-z]{1,6}', s):
        out.add(m.lower())
    for m in re.findall(r'\d+(?:\.\d+)?', s):
        if len(m) <= 4 and not re.match(r'^(19|20)\d{2}$', m):
            out.add(m)
    return out


def pair_ok(stem, ana):
    """只拦最离谱的错位：题干锚点很多（≥4）却和解析零交集。
    数学题干多是符号，同一式子在不同版本写法差异大（`2020^2` vs 展开式），
    校验设太严会误杀正常题，所以只做兜底。"""
    a, b = anchors(stem), anchors(ana)
    if len(a) < 4:
        return True
    return len(a & b) >= 1


BAD_STEM = ('画示意图', '构建模型', '类型一', '类型二', '类型三', '类型四',
            '类型五', '方法点拨', '解题步骤', '知识点', '思路分析')


def stem_broken(stem):
    """题干本身是方法论/栏目话术，不是真题——补解析没有意义，留给题干修复队列"""
    s = norm(re.sub(r'【IMG[^】]*】', '', stem or ''))
    return s.startswith(BAD_STEM)


def norm(s):
    return re.sub(r'\s+', '', s or '')


def key_of(stem):
    s = re.sub(r'【IMG[^】]*】', '', stem or '')
    return norm(s)[:16]


def teacher_text(path, rid):
    media = os.path.join(TMP, str(rid))
    shutil.rmtree(media, ignore_errors=True)
    os.makedirs(media, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(path, media, 'L%d' % rid)
    except Exception:
        return ''
    return norm(''.join(l if isinstance(l, str) else str(l) for l in lines))


def pick_analysis(seg):
    """段里从最早出现的解析标记起算，到段末；没有标记就整段（后面还有长度门槛兜底）"""
    best = None
    for m in ANA_MARKS:
        i = seg.find(m)
        if i >= 0 and (best is None or i < best[0]):
            best = (i, m)
    body = seg[best[0] + len(best[1]):] if best else seg
    body = re.sub(r'【IMG[^】]*】', '', body).strip()
    # 段尾常带下一题的题号（下一题题干没定位上时切不到那儿），反复削掉
    for _ in range(3):
        body = re.sub(r'\d{1,2}[．.、]$', '', body).strip()
    return body


def pick_answer(seg, ana):
    for m in ANS_MARKS:
        i = seg.find(m)
        if i >= 0:
            tail = seg[i + len(m):]
            for j in ANA_MARKS:
                k = tail.find(j)
                if k >= 0:
                    tail = tail[:k]
            tail = re.sub(r'【IMG[^】]*】', '', tail).strip()
            if 0 < len(tail) <= 200:
                return tail
    return ''


def plan(limit=0, cat='B3'):
    rows = list(csv.DictReader(open('data/配对补_未配上归因.csv', encoding='utf-8-sig')))
    rows = [r for r in rows if r['分类'].startswith(cat)]
    if cat == 'A3':
        # A3 里混着「A卷→B卷」这类假配套，只留真配套：学生版→答案版、原卷版→解析版
        rows = [r for r in rows
                if ('学生版' in r['卷名'] and '答案版' in r['候选配套文件'])
                or ('原卷版' in r['卷名'] and '解析版' in r['候选配套文件'])]
    if limit:
        rows = rows[:limit]
    sfx = '' if cat == 'B3' else '_' + cat
    out, full, miss = [], {}, []
    skipped = []
    for r in rows:
        rid = int(r['rid'])
        res = db.q1('SELECT path, name FROM resources WHERE id=?', (rid,))
        if not res:
            continue
        cand = r['候选配套文件']
        tpath = os.path.join(os.path.dirname(res['path']), cand)
        if not os.path.exists(tpath):
            miss.append({'rid': rid, 'name': res['name'], 'why': '配套文件不存在'})
            continue
        text = teacher_text(tpath, rid)
        if len(text) < 200:
            miss.append({'rid': rid, 'name': res['name'], 'why': '教师版没抽出文字'})
            continue
        qs = db.qall('SELECT id, seq, stem, answer, analysis FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
        pos, hitn, cur = {}, 0, 0
        for q in qs:
            k = key_of(q['stem'])
            if len(k) < 8:
                continue
            p = text.find(k, cur)
            if p >= 0:
                pos[q['id']] = p
                cur = p + 1
                hitn += 1
        for i, q in enumerate(qs):
            # 只补「解析为空」的题；已有解析（含人工修过的）一律不动
            if (q['analysis'] or '').strip():
                continue
            p = pos.get(q['id'])
            if p is None:
                continue
            nxt = len(text)
            for q2 in qs[i + 1:]:
                if q2['id'] in pos:
                    nxt = pos[q2['id']]
                    break
            if nxt <= p:
                nxt = len(text)
            seg = text[p:nxt]
            ana = pick_analysis(seg)
            if len(ana) < 60:
                continue          # 太短，多半是题干没解析
            if ana.startswith(key_of(q['stem']) [:8]):
                continue          # 段落还是题干本身
            if stem_broken(q['stem']):
                skipped.append({'rid': rid, 'qid': q['id'], '卷名': res['name'],
                                'why': '题干本身是方法论片段'})
                continue
            if not pair_ok(q['stem'], ana):
                skipped.append({'rid': rid, 'qid': q['id'], '卷名': res['name'],
                                'why': '题干与解析锚点对不上'})
                continue
            ans = pick_answer(seg, ana)
            out.append({'qid': q['id'], 'rid': rid, 'seq': q['seq'], '卷名': res['name'],
                        '段落字数': len(seg), '解析字数': len(ana),
                        '新答案': ans[:60], '解析前60字': ana[:60]})
            full[str(q['id'])] = {'answer': ans, 'analysis': ana}
        print('%s 题 %d，定位命中 %d，可用解析 %d'
              % (res['name'][:38], len(qs), hitn,
                 sum(1 for o in out if o['rid'] == rid)), flush=True)

    with open('data/定位补解析_清单%s.csv' % sfx, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['qid', 'rid', 'seq', '卷名', '段落字数', '解析字数', '新答案', '解析前60字'])
        w.writeheader()
        w.writerows(out)
    json.dump(full, open('data/_loc_full%s.json' % sfx, 'w', encoding='utf-8'), ensure_ascii=False)
    if miss:
        with open('data/定位补解析_未配上%s.csv' % sfx, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['rid', 'name', 'why'])
            w.writeheader()
            w.writerows(miss)
    if skipped:
        with open('data/定位补解析_勾不上%s.csv' % sfx, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['rid', 'qid', '卷名', 'why'])
            w.writeheader()
            w.writerows(skipped)
    print('锚点校验拦下 %d 题（data/定位补解析_勾不上%s.csv）' % (len(skipped), sfx))

    import statistics
    ln = [o['解析字数'] for o in out]
    md = ['# 定位补解析 汇总', '',
          '- 卷数：**%d**，可补题数：**%d**，配不上的卷：**%d**' % (len(rows), len(out), len(miss)),
          '- 解析字数：中位数 %.0f，≥400 字 %d 题（%.1f%%），150–400 字 %d 题，<150 字 %d 题'
          % (statistics.median(ln) if ln else 0,
             sum(1 for x in ln if x >= 400), 100.0 * sum(1 for x in ln if x >= 400) / max(1, len(ln)),
             sum(1 for x in ln if 150 <= x < 400), sum(1 for x in ln if x < 150)),
          '- 有答案：%d 题' % sum(1 for o in out if o['新答案']), '']
    open('data/定位补解析_汇总%s.md' % sfx, 'w', encoding='utf-8').write('\n'.join(md))
    print('\n可补 %d 题；清单 data/定位补解析_清单%s.csv' % (len(out), sfx))


def apply_changes(cat='B3'):
    sfx = '' if cat == 'B3' else '_' + cat
    rows = list(csv.DictReader(open('data/定位补解析_清单%s.csv' % sfx, encoding='utf-8-sig')))
    full = {int(k): v for k, v in json.load(open('data/_loc_full%s.json' % sfx, encoding='utf-8')).items()}
    bak, n = [], 0
    for r in rows:
        qid = int(r['qid'])
        cur = db.q1('SELECT answer, analysis, has_answer FROM questions WHERE id=?', (qid,))
        if cur:
            bak.append({'id': qid, 'answer': cur['answer'], 'analysis': cur['analysis'],
                        'has_answer': cur['has_answer']})
    json.dump(bak, open('data/_loc_bak%s.json' % sfx, 'w', encoding='utf-8'), ensure_ascii=False)
    for r in rows:
        qid = int(r['qid'])
        item = full.get(qid)
        if not item:
            continue
        ana = (item.get('analysis') or '').strip()
        ans = (item.get('answer') or '').strip()
        if not ana:
            continue
        sets, args = ['analysis=?'], [ana]
        if ans and '见解析' not in ans and len(ans) <= 200:
            sets.append('answer=?')
            args.append(ans)
        sets.append('has_answer=1')
        args.append(qid)
        db.execute('UPDATE questions SET %s WHERE id=?' % ','.join(sets), args)
        n += 1
    print('写入 %d 题；原值备份 data/_loc_bak%s.json' % (n, sfx))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    cat = sys.argv[3] if len(sys.argv) > 3 else 'B3'
    try:
        if mode == 'run':
            apply_changes(cat)
        else:
            plan(lim, cat)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
