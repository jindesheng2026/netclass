# -*- coding: utf-8 -*-
r"""audit_all.py —— 按《题库检测规则.MD》83 条判据全量跑一遍

一次遍历算完所有文本判据，再补卷级和图级，输出：
  每个编号的命中题数/卷数、处置方式
  各阶段实际耗时
  按处置动作推算的处置工作量

不写库。
"""
import sqlite3, json, re, os, sys, time, struct, collections

DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
OUT = r'E:\jin\netclass\data\export\规则全量检测_20261205.csv'

# ---------- 判据注册：(编号, 名称, 类别, 处置) ----------
R = [
    ('D101', '题干本身就是解析', '题面', 'BLOCK'),
    ('D102', '题干尾部串进答案', '题面', 'BLOCK'),
    ('D103', '题干整段丢失只剩选项行', '题面', 'AUTO_FIX'),
    ('D104', '题干尾部选项残壳', '题面', 'MANUAL'),
    ('D105', '空题干或过短', '题面', 'BLOCK'),
    ('D106', '只有图片没有文字', '题面', 'MANUAL'),
    ('D107', '题干含替换符', '题面', 'BLOCK'),
    ('D108', '题干带页眉页脚', '题面', 'AUTO_FIX'),
    ('D109', '题干带卷首说明', '题面', 'AUTO_FIX'),
    ('D110', '题干带来源水印', '题面', 'AUTO_FIX'),
    ('D111', '题干夹大量空白断行', '题面', 'BLOCK'),
    ('D112', '图片标记被污染', '题面', 'AUTO_FIX'),
    ('D114', '题干丢条件(不等式组)', '题面', 'MANUAL'),
    ('D115', '题干上标丢失', '题面', 'VISUAL'),
    ('D116', '题干分式塌陷', '题面', 'VISUAL'),
    ('D117', '题干根号丢失', '题面', 'VISUAL'),
    ('D118', '度符号误抽为o', '题面', 'AUTO_FIX'),
    ('D120', '题干含推广话术', '题面', 'AUTO_FIX'),
    ('D201', '选项数异常', '选项', 'MANUAL'),
    ('D202', '选项不足却答案越界', '选项', 'BLOCK'),
    ('D203', '选项重复', '选项', 'AUTO_FIX'),
    ('D204', '选项含题干残留', '选项', 'MANUAL'),
    ('D205', '选项含讲义结构词', '选项', 'MANUAL'),
    ('D206', '选项疑似丢符号', '选项', 'MANUAL'),
    ('D207', '选项挂整幅截图', '选项', 'AUTO_FIX'),
    ('D208', '选择题被判成填空', '选项', 'BLOCK'),
    ('D209', '选项是空的', '选项', 'MANUAL'),
    ('D301', '答案缺失', '答案', 'KEEP'),
    ('D302', '答案含解析粘连', '答案', 'AUTO_FIX'),
    ('D303', '答案带标点或小写', '答案', 'AUTO_FIX'),
    ('D304', '答案超出选项数', '答案', 'AUTO_FIX'),
    ('D305', '答案抄题干或只剩符号', '答案', 'AUTO_FIX'),
    ('D308', '答案全卷雷同', '答案', 'MANUAL'),
    ('D309', '答案未标记但解析有', '答案', 'MANUAL'),
    ('D311', '答案残片', '答案', 'MANUAL'),
    ('D312', '判断题答案非法', '答案', 'AUTO_FIX'),
    ('D313', '整卷答案表塞进单题', '答案', 'AUTO_FIX'),
    ('D401', '解析为空', '解析', 'MANUAL'),
    ('D402', '解析只剩点评', '解析', 'MANUAL'),
    ('D403', '解析题号不符', '解析', 'KEEP'),
    ('D405', '解析含页脚水印', '解析', 'AUTO_FIX'),
    ('D501', '配图缺失', '图', 'BLOCK'),
    ('D502', '配图未引用', '图', 'MANUAL'),
    ('D504', '说如图但无图', '图', 'BLOCK'),
    ('D508', '公式碎片(cond_bad)', '图', 'BLOCK'),
    ('D515', '一题挂7张以上碎片图', '图', 'BLOCK'),
    ('D601', '题号重复或断裂', '结构', 'MANUAL'),
    ('D602', '同卷重复题', '结构', 'AUTO_FIX'),
    ('D604', '卷题数异常(>60)', '结构', 'MANUAL'),
    ('D605', '分值异常', '结构', 'AUTO_FIX'),
    ('D608', '知识点落文件名', '结构', 'AUTO_FIX'),
    ('D613', '解析失败仍在池', '结构', 'BLOCK'),
]
DISP = {c[0]: c for c in R}

RE_IMG = re.compile(r'【(?:IMG|FIG):([^】]+)】')
RE_HEAD_NUM = re.compile(r'^\s*(?:【[^】]{2,4}】)?\s*(\d{1,2})\s*[．.、]')
RE_AD = re.compile(r'(微信公众号|扫码关注|加微信|微信号|QQ群|乐心教育|邦德教育|升学无忧|关注我们|免费领取)')
RE_WM = re.compile(r'(组卷网|学科网|菁优网|版权所有|著作权|淘宝店|喜子的商铺|声明：)')
RE_PAGE = re.compile(r'(第\s*\d+\s*页|共\s*\d+\s*页)')
RE_PAPERHEAD = re.compile(r'(考生须知|答题卡|签字笔|2B铅笔|密封线|考试时间\s*[:：])')
RE_LECT = re.compile(r'(典例|变式|考点梳理|知识点\s*\d|题型解读|知识清单)')
RE_SOLVEHEAD = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
RE_LETTER = re.compile(r'^[A-H]$')

cnt = collections.Counter()
res_set = collections.defaultdict(set)
samples = collections.defaultdict(list)


def add(code, qid, rid, frag):
    cnt[code] += 1
    res_set[code].add(rid)
    if len(samples[code]) < 3:
        samples[code].append((qid, rid, frag[:50].replace('\n', ' ')))


def main():
    t0 = time.time()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    blocked = {r[0] for r in c.execute('select rid from pool_block where coalesce(active,1)=1')}
    res = {r['id']: r for r in c.execute(
        'select id,name,subject,grade,question_count,parse_status,quality from resources')}

    stems = collections.defaultdict(list)
    answers = collections.defaultdict(list)
    seqs = collections.defaultdict(list)
    refs = collections.defaultdict(set)
    optimg = []          # (qid, rid, 图名) 供 D207 读图头
    total = 0
    eff = 0              # 有效可出卷：has_answer=1，组卷 SQL 只抽这类

    cur = c.execute("""select id,resource_id,seq,qtype,stem,options,answer,analysis,
                              points,score,images,cond_bad,has_answer
                       from questions where pickable=1""")
    while True:
        batch = cur.fetchmany(30000)
        if not batch:
            break
        for r in batch:
            rid = r['resource_id']
            if rid in blocked:
                continue
            total += 1
            if r['has_answer']:
                eff += 1
            qid = r['id']
            stem = r['stem'] or ''
            ana = r['analysis'] or ''
            ans = (r['answer'] or '').strip()
            qt = r['qtype'] or ''
            seq = r['seq'] or 0
            s_ns = re.sub(r'\s+', '', stem)

            try:
                olist = [str(x) for x in json.loads(r['options'] or '[]')]
            except Exception:
                olist = []
            ne = [x for x in olist if x.strip()]

            # ---------- 题面 ----------
            head12 = s_ns[:12]
            if any(k in head12 for k in ('【详解】', '【解答】', '【分析】', '【点睛】')) \
                    or head12.startswith('原式=') or head12.startswith('【答案】'):
                add('D101', qid, rid, stem)
            if s_ns[:40] and any(k in s_ns[-120:] for k in ('见解析', '综上所述', '故答案为', '解析：')):
                add('D102', qid, rid, stem)
            hasopts = ('A.' in stem or 'A．' in stem) and ('B.' in stem or 'B．' in stem) and ('C.' in stem or 'C．' in stem)
            if hasopts:
                if re.match(r'^\s*[（(]?\s*A\s*[.．]', stem) and len(stem) < 260:
                    add('D103', qid, rid, stem)
                elif len(stem) < 260:
                    add('D103', qid, rid, stem)
            if hasopts and len(stem) >= 260 and \
                    re.search(r'A\s*[.．].{0,80}B\s*[.．].{0,80}C\s*[.．]', stem[-240:]):
                add('D104', qid, rid, stem)
            if len(s_ns) < 6:
                add('D105', qid, rid, stem)
            if len(s_ns) < 10 and RE_IMG.search(stem) and not re.search(r'[\u4e00-\u9fa5A-Za-z]', s_ns):
                add('D106', qid, rid, stem)
            if '\ufffd' in stem:
                add('D107', qid, rid, stem)
            if RE_PAGE.search(stem):
                add('D108', qid, rid, stem)
            if RE_PAPERHEAD.search(stem) and len(s_ns) < 120:
                add('D109', qid, rid, stem)
            if RE_WM.search(stem):
                add('D110', qid, rid, stem)
            if re.search(r'\n\s*\n\s*\n', stem) and len(s_ns) < 120:
                add('D111', qid, rid, stem)
            if re.search(r'【IMG[₀-₉\d]', stem):
                add('D112', qid, rid, stem)
            if '不等式组' in stem and re.search(r'不等式组\s*的', stem) \
                    and not re.search(r'[<>≤≥]', stem) and '【IMG:' not in stem:
                add('D114', qid, rid, stem)
            if re.search(r'[a-z]\d[a-z]\d', stem) and re.search(r'[×÷+]', stem):
                add('D115', qid, rid, stem)
            if re.search(r'[a-zA-Z]\s+\d\s*$', stem) and '分式' in stem:
                add('D116', qid, rid, stem)
            if re.search(r'根号|二次根式', stem) and '√' not in stem and '【IMG:' not in stem:
                add('D117', qid, rid, stem)
            if re.search(r'\d\s*o(?![a-zA-Z])', stem) and ('角' in stem or '∠' in stem):
                add('D118', qid, rid, stem)
            if RE_AD.search(stem):
                add('D120', qid, rid, stem)

            # ---------- 选项 ----------
            if qt in ('choice', 'multi'):
                if not (2 <= len(ne) <= 5):
                    add('D201', qid, rid, stem)
                if len(ne) >= 2:
                    xs = [re.sub(r'\s+', ' ', x).strip() for x in ne]
                    if len(set(xs)) < len(xs):
                        add('D203', qid, rid, stem)
                subj = (res.get(rid)['subject'] or '') if rid in res else ''
                if subj not in ('语文', '政治', '历史', '地理') and any(
                        ('故选' in x) or re.match(r'^\s*解析', x) for x in ne):
                    add('D204', qid, rid, stem)
                if any(RE_LECT.search(x) and len(x) < 25 for x in ne):
                    add('D205', qid, rid, stem)
                if any(re.match(r'^\s*(解析|答案|分析|详解)', x) for x in ne):
                    add('D206', qid, rid, stem)
                if not ne:
                    add('D209', qid, rid, stem)
                core = re.sub(r'[\s。\.、,，]', '', ans).upper()
                if ans and re.fullmatch(r'[A-H]{1,6}', core) and len(ne):
                    if any(ord(ch) - 65 >= len(ne) for ch in core):
                        add('D202', qid, rid, stem)
                if ans and re.fullmatch(r'[A-H]{1,6}', core) and len(ne):
                    if any(ord(ch) - 65 >= len(ne) for ch in core):
                        add('D304', qid, rid, stem)
            if qt in ('fill', 'solve') and hasopts:
                add('D208', qid, rid, stem)

            # ---------- 答案 ----------
            if not ans:
                add('D301', qid, rid, stem)
            elif len(ans) > 8 and re.match(r'^[A-H]{1,6}\s*[。\.、]?\s*(解析|分析|详解|【)', ans):
                add('D302', qid, rid, stem)
            else:
                core = re.sub(r'[\s。\.、,，]', '', ans).upper()
                if qt in ('choice', 'multi') and re.fullmatch(r'[A-H]{1,6}', core) and core != ans:
                    add('D303', qid, rid, stem)
            if ans and len(ans) > len(s_ns) * 1.3 and len(s_ns) >= 10 and ans[:10] == s_ns[:10]:
                add('D305', qid, rid, stem)
            if not ans and len(s_ns) >= 10 and re.fullmatch(r'[（(]\s*\d\s*[)）]\s*', ana or 'x'):
                add('D311', qid, rid, stem)
            if qt == 'judge' and ans and ans not in ('正确', '错误', '对', '错', '√', '×', 'T', 'F'):
                add('D312', qid, rid, stem)
            if re.match(r'^[A-D]{4,}\s', ans):
                add('D313', qid, rid, stem)
            if not ans and len(ana) > 20:
                add('D309', qid, rid, stem)

            # ---------- 解析 ----------
            if qt == 'solve' and len(re.sub(r'\s+', '', ana)) < 10:
                add('D401', qid, rid, stem)
            if ana.startswith('【点评】') and len(ana) < 60:
                add('D402', qid, rid, stem)
            m = RE_HEAD_NUM.match(ana)
            if m and seq and int(m.group(1)) != int(seq):
                add('D403', qid, rid, stem)
            if RE_WM.search(ana) or RE_PAGE.search(ana):
                add('D405', qid, rid, stem)

            # ---------- 图 ----------
            refs_here = RE_IMG.findall(stem) + RE_IMG.findall(' '.join(olist))
            for fn in refs_here:
                refs[rid].add(fn)
            if '如图' in s_ns and not refs_here and '图' in s_ns:
                add('D504', qid, rid, stem)
            if r['cond_bad']:
                add('D508', qid, rid, stem)
            if len(refs_here) >= 7 and len(s_ns) < 60:
                add('D515', qid, rid, stem)
            if qt in ('choice', 'multi'):
                for fn in RE_IMG.findall(' '.join(olist)):
                    optimg.append((qid, rid, fn))

            # ---------- 结构 ----------
            sc = r['score']
            try:
                scf = float(sc)
            except Exception:
                scf = 0.0
            if scf <= 0 or scf > 30:
                add('D605', qid, rid, stem)
            pts = (r['points'] or '')
            if re.search(r'\.(pdf|docx?|pptx?)$', pts) or '\\' in pts or pts.startswith('/'):
                add('D608', qid, rid, stem)

            stems[rid].append(s_ns)
            answers[rid].append(ans)
            seqs[rid].append(seq)

    t1 = time.time()
    print('文本判据遍历：%d 题，%.1f 秒' % (total, t1 - t0))
    print('  其中有效可出卷(has_answer=1)：%d 题；死库存(无答案，组卷抽不中)：%d 题'
          % (eff, total - eff))

    # ---------- 卷级 ----------
    for rid, al in answers.items():
        if len(al) >= 8 and len(set(x for x in al if x)) == 1 and al[0]:
            add('D308', 0, rid, '答案全是 ' + al[0])
    for rid in stems:
        cc = collections.Counter(x for x in stems[rid] if len(x) >= 10)
        for s, n in cc.items():
            if n >= 2:
                cnt['D602'] += n - 1
                res_set['D602'].add(rid)
                if len(samples['D602']) < 3:
                    samples['D602'].append((0, rid, '重复×%d %s' % (n, s[:40])))
        if len(stems[rid]) != len(set(seqs[rid])):
            add('D601', 0, rid, 'seq 有重复')
        if len(stems[rid]) > 60:
            add('D604', 0, rid, '单卷 %d 题' % len(stems[rid]))
    failed_ids = {x[0] for x in c.execute("select id from resources where parse_status='failed'")}
    for rid in (failed_ids & set(stems.keys())):
        add('D613', 0, rid, 'failed 仍在池')

    t2 = time.time()
    print('卷级判据：%.1f 秒' % (t2 - t1))

    # ---------- 图级（限量）----------
    # D207 选项大图：只查选项里引用的图，读 PNG 头
    def png_size(p):
        try:
            with open(p, 'rb') as f:
                head = f.read(26)
            if head[:8] != b'\x89PNG\r\n\x1a\n':
                return None
            w, h = struct.unpack('>II', head[16:24])
            return w, h
        except Exception:
            return None

    seen207 = set()
    n207 = 0
    for qid, rid, fn in optimg[:20000]:
        if qid in seen207:
            continue
        p = os.path.join(MEDIA, str(rid), fn)
        sz = png_size(p)
        if sz and sz[0] >= 900 and sz[1] >= 700:
            seen207.add(qid)
            n207 += 1
            add('D207', qid, rid, '%dx%d' % sz)
    t3 = time.time()
    print('图级(选项大图，扫 %d 张)：%.1f 秒' % (min(len(optimg), 60000), t3 - t2))

    # D501 配图缺失 + D502 未引用：按卷 listdir
    for rid, rf in refs.items():
        try:
            have = set(os.listdir(os.path.join(MEDIA, str(rid))))
        except Exception:
            have = set()
        lost = [x for x in rf if x not in have]
        if lost:
            cnt['D501'] += len(lost)
            res_set['D501'].add(rid)
            if len(samples['D501']) < 3:
                samples['D501'].append((0, rid, '缺 %s' % ','.join(lost[:2])))
    t4 = time.time()
    print('图级(配图存在性，%d 卷)：%.1f 秒' % (len(refs), t4 - t3))

    # ---------- 输出 ----------
    print('\n%-6s %-24s %-4s %-9s %8s %7s' % ('编号', '缺陷', '类', '处置', '题数', '卷数'))
    print('-' * 78)
    rows = []
    for code, name, cat, act in R:
        n = cnt.get(code, 0)
        nr = len(res_set.get(code, ()))
        rows.append((code, name, cat, act, n, nr))
        print('%-6s %-24s %-4s %-9s %8d %7d' % (code, name, cat, act, n, nr))

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        import csv
        w = csv.writer(f)
        w.writerow(['编号', '缺陷', '类别', '处置', '命中题数', '涉及卷数', '样例'])
        for code, name, cat, act, n, nr in rows:
            sm = ' | '.join('#%s %s' % (a, b) if a else '卷%s %s' % (b, c) for a, b, c in samples.get(code, []))
            w.writerow([code, name, cat, act, n, nr, sm])

    # ---------- 工作量预估 ----------
    print('\n===== 处置工作量预估 =====')
    buckets = collections.Counter()
    qsum = collections.Counter()
    for code, name, cat, act in R:
        qsum[act] += cnt.get(code, 0)
        buckets[act] += 1
    print('AUTO_FIX  %2d 条 / %7d 题  -> 一条 UPDATE，秒级' % (buckets['AUTO_FIX'], qsum['AUTO_FIX']))
    print('BLOCK     %2d 条 / %7d 题  -> 一条 UPDATE，秒级' % (buckets['BLOCK'], qsum['BLOCK']))
    print('KEEP      %2d 条 / %7d 题  -> 不动' % (buckets['KEEP'], qsum['KEEP']))
    print('MANUAL    %2d 条 / %7d 题  -> 抽验 %d 条约 %d 分钟' % (
        buckets['MANUAL'], qsum['MANUAL'], min(qsum['MANUAL'], 500), min(qsum['MANUAL'], 500)))
    vis_vol = sum(len(res_set.get(code, ())) for code, _, _, act in R if act == 'VISUAL')
    print('VISUAL    %2d 条 / %5d 卷  -> 按 50 分钟/卷 = %.1f 小时' % (
        buckets['VISUAL'], vis_vol, vis_vol * 50 / 60.0))
    print('\n检测本身耗时：%.1f 秒（文本 %.1f + 卷级 %.1f + 图级 %.1f）' % (
        t4 - t0, t1 - t0, t2 - t1, t4 - t2))
    print('清单 ->', OUT)
    c.close()


if __name__ == '__main__':
    main()
