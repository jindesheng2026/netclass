# -*- coding: utf-8 -*-
"""选项被切碎（综合题压成选择题）→ 拼回正文

被解析成 choice、但 A–D 里装着 (1)(2)(3) 小问、表格、数据、长段的，一律拼回题干正文，
题型按有无填空线改判 fill / solve，选项清空。

对外两个入口：
  looks_split(q) -> bool          判断是否疑似被切碎
  apply(q) -> bool                就地改 q（dict）：stem / options / qtype / answer / has_answer
解析流程里直接调用（parse_v2、parser 产物都适用），也可 CLI 修库：
  python unsplit_fix.py dry 初中      # 只看
  python unsplit_fix.py run 初中
"""
import os, re, sys, json, sqlite3, gzip, time

APP = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(APP, 'data', 'app.db')

LEC = re.compile(r'专项训练|压轴|专题|学生版|讲练|复习|学案|讲义|专练|强化训练|精选')
SUBQ = re.compile(r'[（(]\s*[1-9１-９]\s*[）)]|[①②③④⑤⑥]|_{2,}|＿{2,}')
# 教辅模块标记：出现在选项里说明是「下一讲的内容粘进来了」，不是综合题的小问
POLL = re.compile(r'(解题步骤|解题技巧|解题思路|解题方法|方法点拨|答题技巧|答案与解析|题型解读|命题点|易错点|满分攻略|'
                  r'考点\s*[：:]|知识点\s*[：:]|技巧[一二三四五]|【解析】|【分析】|【点评】|【答案】|'
                  r'\s\d{1,3}\s*[（(]\s*20\d{2}[·・])')
TAIL = re.compile(r'(?m)\n\s*(?:\d{1,3}\s*[．.、]\s*[^\d\s]|[一二三四五六七八九十]{1,2}、|【变式|类型[一二三四五六七八九十]|例\s*\d|阅读下面|阅读《|综合性学习|语句乐园|目标达成|中考试题链接|口语交际|写作训练|作文)')


def cut_pollution(q):
    """选项尾巴粘了下一讲的「解题步骤/（2021·xx）…」：就地剪掉，保住选择题"""
    opts = q.get('options') or []
    if not opts:
        return False
    last = str(opts[-1] or '')
    m = POLL.search(last)
    if not m or m.start() < 2:
        return False
    cut = last[:m.start()].rstrip(' ,，、;；')
    if not cut:
        return False
    q['options'] = list(opts[:-1]) + [cut]
    return True


def looks_split(q):
    if q.get('qtype') not in ('choice', 'multi', None, ''):
        return False
    opts = q.get('options') or []
    if len(opts) != 4:
        return False
    opts = [str(o or '') for o in opts]
    last, head = opts[-1], opts[:-1]
    if POLL.search(last):
        return False
    if len(last) >= 150 and (SUBQ.search(last) or '\n' in last) and sum(len(o) for o in head) >= 60:
        return True
    return False


def looks_split_old(q):
    if q.get('qtype') not in ('choice', 'multi', None, ''):
        return False
    opts = q.get('options') or []
    if len(opts) != 4:
        return False
    opts = [str(o or '') for o in opts]
    last, head = opts[-1], opts[:-1]
    if len(last) >= 150 and (SUBQ.search(last) or '\n' in last):
        return True
    if all(len(o) <= 100 for o in head) and SUBQ.search(last) and len(last) >= 80:
        return True
    return False


def rebuild(stem, opts):
    lines = ['%s．%s' % ('ABCD'[i], str(o).strip()) for i, o in enumerate(opts)]
    return (stem or '').rstrip() + '\n' + '\n'.join(lines)


def trim_tail(stem):
    d = stem.find('D．')
    if d < 0:
        return stem
    m = TAIL.search(stem, d)
    if not m:
        return stem
    cut = stem[:m.start()].rstrip()
    return cut if len(cut) >= 40 else stem


def apply(q):
    """就地修正，返回 True 表示动过（先剪掉粘进来的下一讲，再判断是否压成选择题）"""
    changed = cut_pollution(q)
    if not looks_split(q):
        return changed
    stem = trim_tail(rebuild(q.get('stem') or '', q['options']))
    stem = re.sub(r'[ \t]{3,}', '  ', stem)
    qt = 'fill' if SUBQ.search(stem) and ('_' in stem) else 'solve'
    ans = str(q.get('answer') or '').strip()
    if re.match(r'^[A-DＡ-Ｄ]$', ans):   # 选择题字母对解答题没意义
        ans = ''
    q['stem'] = stem
    q['options'] = []
    q['qtype'] = qt
    q['answer'] = ans
    q['has_answer'] = 1 if ans else 0
    q['cond_bad'] = 0
    q['cond_reason'] = None
    return True


def _idx(con):
    d = {}
    for r in con.execute("select stem, answer from questions where coalesce(has_answer,0)=1 and length(answer)>1"):
        k = re.sub(r'\s+', '', r['stem'] or '')[:60]
        d.setdefault(k, r['answer'])
    return d


def main(scope='初中', mode='run'):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    stage = '初中' if scope == '初中' else ''
    where = "q.cond_reason LIKE '%压成选择题%'"
    args = []
    if stage:
        where += ' AND r.stage=?'
        args.append(stage)
    rows = con.execute('select q.*, r.name rname, r.category rcat from questions q join resources r on r.id=q.resource_id '
                       'where ' + where, args).fetchall()
    todo = []
    skip_lec = 0
    for q in rows:
        d = dict(q, options=json.loads(q['options'] or '[]'))
        if LEC.search(q['rname'] or '') or (q['rcat'] or '') in ('教辅整书',):
            skip_lec += 1
            continue
        if looks_split(d):
            todo.append(d)
    print('候选 %d 道（跳过讲义型 %d 道），可拼 %d 道' % (len(rows), skip_lec, len(todo)))
    if mode == 'dry' or not todo:
        return
    ts = time.strftime('%Y%m%d_%H%M%S')
    bp = os.path.join(APP, 'data', 'backup', '解析流程_选项拼回_%s_%s.jsonl.gz' % (scope, ts))
    idx = _idx(con)
    n = borrow = 0
    with gzip.open(bp, 'wt', encoding='utf-8') as f:
        for q in todo:
            f.write(json.dumps({k: q[k] for k in ('id', 'stem', 'options', 'qtype', 'answer', 'has_answer')}, ensure_ascii=False) + '\n')
            stem0 = q['stem']
            if apply(q) and not q['answer']:
                k = re.sub(r'\s+', '', stem0 or '')[:60]
                if k in idx:
                    q['answer'], q['has_answer'] = idx[k], 1
                    borrow += 1
            con.execute('update questions set stem=?, options=?, qtype=?, answer=?, has_answer=?, cond_bad=0, cond_reason=NULL where id=?',
                        (q['stem'], '[]', q['qtype'], q['answer'], q['has_answer'], q['id']))
            n += 1
    con.commit()
    con.close()
    print('拼回 %d 道，借到答案 %d 条；备份 %s' % (n, borrow, bp))


if __name__ == '__main__':
    main(sys.argv[2] if len(sys.argv) > 2 else '初中', sys.argv[1] if len(sys.argv) > 1 else 'run')
