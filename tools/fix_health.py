# -*- coding: utf-8 -*-
r"""fix_health.py —— 体检结果的处置执行器

A 档：字段规整，规则确定，不改题意
  A1 分值异常 -> 按题型补 3/3/8
  A2 答案带标点/小写 -> 去标点、转大写
  A3 答案含解析粘连 -> 截取字母头
  A4 题干尾部选项残壳 -> 正则清掉（有保护：只清全空壳）

B 档：把废题移出池（pickable=0），不改内容
  B1 题干只剩选项行
  B2 题干是解答开头
  B3 配图缺失

用法：
  python tools\fix_health.py            # 只统计，不动库
  python tools\fix_health.py --apply A
  python tools\fix_health.py --apply B
"""
import sqlite3, json, re, sys, time, collections

DB = r'E:\jin\netclass\data\app.db'
APPLY = None
if '--apply' in sys.argv:
    APPLY = sys.argv[sys.argv.index('--apply') + 1].upper()

RE_LETTER = re.compile(r'^[A-H]$')
SHELL_ONLY = re.compile(r'[\sA-DＡ-Ｄ.．、,，;；()（）]*$')


def clean_ans(ans):
    a = (ans or '').strip()
    m = re.match(r'^([A-Ha-h]{1,6})\s*[。\.、,，]?\s*(解析|分析|详解|【)?', a)
    if m and m.group(1):
        return m.group(1).upper()
    a2 = a.replace('。', '').replace('，', ',').replace('、', ',').strip()
    if re.fullmatch(r'[A-Ha-h]{1,6}', a2):
        return a2.upper()
    return None


def clean_tail(stem):
    """只清全空壳尾巴，返回新题干或 None 表示不动"""
    m = re.search(r'[（(]\s*[)）]', stem)
    if m:
        tail = stem[m.end():]
        if tail.strip() and ('A' in tail or 'Ａ' in tail) and SHELL_ONLY.fullmatch(tail):
            return stem[:m.end()].rstrip()
    m2 = re.search(r'A\s*[.．]\s*B\s*[.．]', stem)
    if m2:
        tail = stem[m2.start():]
        if SHELL_ONLY.fullmatch(tail):
            return stem[:m2.start()].rstrip()
    return None


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    blocked = {r[0] for r in c.execute('select rid from pool_block where coalesce(active,1)=1')}
    res = {r['id']: r for r in c.execute('select id,name,subject,grade,question_count from resources')}

    plan = collections.defaultdict(list)   # tag -> [(qid, span, newval)]
    rows = c.execute("""select id,resource_id,seq,qtype,stem,options,answer,score
                        from questions where pickable=1""")
    for r in rows:
        rid = r['resource_id']
        if rid in blocked:
            continue
        stem = r['stem'] or ''
        ans = (r['answer'] or '').strip()
        qt = r['qtype'] or ''
        try:
            olist = [x for x in json.loads(r['options'] or '[]') if str(x).strip()]
        except Exception:
            olist = []

        # A1
        try:
            scf = float(r['score'])
        except Exception:
            scf = 0.0
        if scf <= 0 or scf > 30:
            new = {'choice': 3, 'multi': 3, 'fill': 3}.get(qt, 8)
            plan['A1'].append((r['id'], rid, new))

        # A2 / A3
        if ans and not RE_LETTER.match(ans):
            core = re.sub(r'[\s。\.、,，]', '', ans).upper()
            if re.fullmatch(r'[A-H]{1,6}', core) and core != ans:
                plan['A2'].append((r['id'], rid, core))
            elif len(ans) > 6 and re.match(r'^[A-Ha-h]{1,6}\s*[。\.、,，]?\s*(解析|分析|详解|【)', ans):
                na = clean_ans(ans)
                if na and len(na) <= 6:
                    plan['A3'].append((r['id'], rid, na))

        # A4
        st = clean_tail(stem)
        if st and len(re.sub(r'\s+', '', st)) >= 6:
            plan['A4'].append((r['id'], rid, st))

        # B1
        if (('A.' in stem or 'A．' in stem) and ('B.' in stem or 'B．' in stem)
                and ('C.' in stem or 'C．' in stem) and len(stem) < 260
                and re.match(r'^\s*[（(]?\s*A\s*[.．]', stem)):
            plan['B1'].append((r['id'], rid, None))

    # ---- 统计 ----
    print('模式：%s\n' % ('执行 ' + APPLY if APPLY else '只统计（dry-run）'))
    print('%-4s %7s %7s' % ('档', '题数', '卷数'))
    print('-' * 30)
    for t in ('A1', 'A2', 'A3', 'A4', 'B1'):
        v = plan.get(t, [])
        print('%-4s %7d %7d' % (t, len(v), len({x[1] for x in v})))

    if 'A1' in plan:
        byres = collections.Counter(x[1] for x in plan['A1'])
        print('\n分值异常涉及 %d 卷，单卷最多 %d 题' % (len(byres), max(byres.values())))

    if 'B1' in plan:
        per = collections.defaultdict(int)
        for _, rid, _ in plan['B1']:
            per[rid] += 1
        whole = [rid for rid, n in per.items()
                 if n >= (res.get(rid)['question_count'] or 0) * 0.8]
        print('\nB1 题干全丢：%d 题 / %d 卷，其中整卷几乎全丢 %d 卷（应整卷进闸）'
              % (len(plan['B1']), len(per), len(whole)))

    if not APPLY:
        print('\n未改动数据库。加 --apply A 或 --apply B 执行。')
        c.close()
        return

    # ---- 执行 ----
    n_ok = 0
    try:
        if APPLY == 'A':
            for qid, rid, val in plan.get('A1', []):
                c.execute('update questions set score=? where id=?', (val, qid)); n_ok += 1
            for t in ('A2', 'A3'):
                for qid, rid, val in plan.get(t, []):
                    c.execute('update questions set answer=? where id=?', (val, qid)); n_ok += 1
            for qid, rid, val in plan.get('A4', []):
                c.execute('update questions set stem=? where id=?', (val, qid)); n_ok += 1
        elif APPLY == 'B':
            per = collections.defaultdict(int)
            for qid, rid, _ in plan.get('B1', []):
                c.execute('update questions set pickable=0 where id=?', (qid,)); n_ok += 1
                per[rid] += 1
            for rid, n in per.items():
                total_q = (res.get(rid)['question_count'] or 0)
                if n >= 5 and n >= total_q * 0.8:
                    c.execute("""insert or replace into pool_block(rid,level,reason,added,note,active)
                                 values(?,?,?,?,?,1)""",
                              (rid, 'Q', 'qc:stemlost', time.strftime('%Y-%m-%d'), '题干整段丢失', ))
                    n_ok += 1
        c.commit()
        print('\n已提交 %d 条改动' % n_ok)
    except Exception as e:
        c.rollback()
        print('\n出错已回滚：%s' % e)
    c.close()


if __name__ == '__main__':
    main()
