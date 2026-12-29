# -*- coding: utf-8 -*-
"""题库版权风险审计：解析文本重复度 + 机构指纹

只读，不改库。
输出：
  data/版权审计_总览.csv
  data/版权审计_重复解析TOP.csv
  data/版权审计_卷级.csv
  data/版权审计_机构指纹.csv
"""
import os, re, csv, hashlib, sqlite3, collections

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
DB = 'data/app.db'

# 教辅机构/平台指纹（出现在正文或卷名里）
ORG_WORDS = ['组卷网', '菁优网', '学科网', '21世纪教育网', '二一教育', '原创力文档',
             '百度文库', '豆丁', '道客巴巴', '教习网', '中考网', '无忧考网', '文库']
# 解析体例标签（教辅机构高度特征化的结构）
TAG_WORDS = ['【点睛】', '【点评】', '【分析】', '【详解】', '【解答】', '【考点】',
             '【难度】', '【专题】', '【小题】', '【试题解析】', '【答案】']
# 权利声明类
RIGHT_WORDS = ['版权所有', '侵权必究', '未经许可', '不得转载', '违者必究', '仅供学习']


def norm(s):
    s = re.sub(r'[\s\u3000]+', '', s or '')
    return s


def h(s):
    return hashlib.md5(s.encode('utf-8', 'ignore')).hexdigest()[:16]


def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

    # ---------- 1. 资源层：卷名/路径里的机构名 ----------
    res = db.execute("SELECT id,name,path,subject,stage,dup_of FROM resources").fetchall()
    res_org = collections.Counter()
    res_rows = []
    for r in res:
        blob = (r['name'] or '') + ' ' + (r['path'] or '')
        hit = [w for w in ORG_WORDS if w in blob]
        for w in hit:
            res_org[w] += 1
        if hit:
            res_rows.append({'id': r['id'], 'name': r['name'], 'subject': r['subject'],
                             'stage': r['stage'], 'org_hit': '/'.join(hit)})
    print('资源总数 %d，卷名/路径命中机构名 %d 份' % (len(res), len(res_rows)))

    # ---------- 2. 题层：解析文本重复度 + 正文指纹 ----------
    total = with_ana = 0
    ana_hash = {}             # 全文hash -> [cnt, 首个rid, 跨卷标记]
    pref_hash = {}            # 前120字hash -> cnt
    word_cnt = collections.Counter()
    per_res = collections.Counter()      # rid -> 与其他卷重复的题数
    per_res_total = collections.Counter()
    samples = {}
    by_subject_ana = collections.Counter()
    subj_of_res = {r['id']: (r['subject'] or '') for r in res}

    cur = db.execute("""SELECT id,resource_id,subject_of.id AS x FROM questions LIMIT 0""") if False else None
    cur = db.execute("SELECT id,resource_id,analysis,stem FROM questions WHERE COALESCE(analysis,'')<>''")
    buf = cur.fetchmany(5000)
    while buf:
        for q in buf:
            total += 1
            a = q['analysis'] or ''
            n = norm(a)
            if len(n) < 20:
                continue
            with_ana += 1
            for w in TAG_WORDS:
                if w in a:
                    word_cnt[w] += 1
            for w in ORG_WORDS + RIGHT_WORDS:
                if w in a:
                    word_cnt[w + '(正文)'] += 1
            k = h(n)
            rec = ana_hash.get(k)
            rid = q['resource_id']
            if rec is None:
                ana_hash[k] = [1, rid, 0, {rid: 1}]
                samples[k] = n[:52]
            else:
                rec[0] += 1
                if rec[1] != rid:
                    rec[2] = 1
                if len(rec[3]) < 8:
                    rec[3][rid] = rec[3].get(rid, 0) + 1
            per_res_total[rid] += 1
            pk = h(n[:120])
            pref_hash[pk] = pref_hash.get(pk, 0) + 1
        buf = cur.fetchmany(5000)

    dup_groups = [(k, v) for k, v in ana_hash.items() if v[0] >= 2]
    dup_q = sum(v[0] for _, v in dup_groups)
    cross = [(k, v) for k, v in dup_groups if v[2]]
    cross_q = sum(v[0] for _, v in cross)
    pref_dup = sum(c for c in pref_hash.values() if c >= 2)

    # 卷级：只统计跨卷共享的解析
    per_res_total_rid = {}
    for q_rid, c in per_res_total.items():
        per_res_total_rid[q_rid] = {'n': c, 'dup': 0}
    for k, v in cross:
        for rid, c in v[3].items():
            if rid in per_res_total_rid:
                per_res_total_rid[rid]['dup'] += c

    print('\n===== 解析文本重复度 =====')
    print('有解析字段的题：%d' % total)
    print('有效解析（≥20字）：%d' % with_ana)
    print('唯一解析文本：%d' % len(ana_hash))
    print('完全重复的解析组：%d 组，覆盖 %d 题（%.1f%%）'
          % (len(dup_groups), dup_q, dup_q / max(with_ana, 1) * 100))
    print('跨卷重复（同一段解析出现在≥2份卷）：%d 组，%d 题（%.1f%%）'
          % (len(cross), cross_q, cross_q / max(with_ana, 1) * 100))
    print('前120字撞车（去掉细节差异后仍雷同）：%d 题（%.1f%%）'
          % (pref_dup, pref_dup / max(with_ana, 1) * 100))

    # ---------- 3. 输出 ----------
    with open('data/版权审计_总览.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['指标', '数值'])
        for k, v in [('资料总数', len(res)), ('卷名含机构名', len(res_rows)),
                     ('有解析字段题数', total), ('有效解析题数', with_ana),
                     ('唯一解析文本数', len(ana_hash)), ('完全重复解析组', len(dup_groups)),
                     ('完全重复覆盖题数', dup_q), ('跨卷重复解析组', len(cross)),
                     ('跨卷重复题数', cross_q), ('前120字雷同题数', pref_dup)]:
            w.writerow([k, v])

    top = sorted(dup_groups, key=lambda x: -x[1][0])[:200]
    with open('data/版权审计_重复解析TOP.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['出现次数', '是否跨卷', '首现卷id', '解析开头'])
        for k, v in top:
            w.writerow([v[0], '是' if v[2] else '否', v[1], samples.get(k, '')])

    with open('data/版权审计_机构指纹.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['特征', '命中资源数' if 0 else '命中题数', '类型'])
        for wd, c in word_cnt.most_common():
            w.writerow([wd, c, '正文'])
        for wd, c in res_org.most_common():
            w.writerow([wd, c, '卷名'])

    with open('data/版权审计_卷级.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['resource_id', 'subject', '有解析题数', '与他卷雷同题数', '雷同占比%', '卷名'])
        name_of = {r['id']: r['name'] for r in res}
        rows = []
        for rid, d in per_res_total_rid.items():
            rows.append((rid, subj_of_res.get(rid, ''), d['n'], d['dup'],
                         round(d['dup'] / max(d['n'], 1) * 100, 1), name_of.get(rid, '')))
        rows.sort(key=lambda x: -x[3])
        for r in rows[:3000]:
            w.writerow(list(r))
    print('\n===== 全卷雷同率最高的卷（前12）=====')
    for r in rows[:12]:
        print('  %5d %-4s %3d题中%3d题雷同 %5.1f%%  %s' % (r[0], r[1], r[2], r[3], r[4], (r[5] or '')[:34]))

    print('\n===== 机构特征命中（正文）=====')
    for wd, c in word_cnt.most_common(18):
        print('  %-12s %d' % (wd, c))
    print('\n===== 卷名/路径命中机构名 =====')
    for wd, c in res_org.most_common(10):
        print('  %-12s %d 份' % (wd, c))

    print('\n===== 重复最多的解析（前10）=====')
    for k, v in top[:10]:
        print('  ×%-4d %s %s' % (v[0], '跨卷' if v[2] else '同卷', samples.get(k, '')[:44]))


if __name__ == '__main__':
    main()
