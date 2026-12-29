# -*- coding: utf-8 -*-
"""题库病害台账 + 扫描入口
用法：
  python tools\\issue_scan.py --init        建表并登记已知病害（幂等）
  python tools\\issue_scan.py --list        看台账
  python tools\\issue_scan.py --scan R01    扫一类（输出同类量 / 卷数 / 抽样）
  python tools\\issue_scan.py --scan all    扫全部（出存量体检 CSV）
"""
import sqlite3, re, sys, csv, os, json, datetime
DB = r'E:\jin\netclass\data\app.db'
EXP = r'E:\jin\netclass\data\export'
TODAY = datetime.date.today().strftime('%Y%m%d')

FRAG = re.compile(r'(?:^|\n)\s*1(?: 1){3,}\s*(?:\n|$)')
BLANK = re.compile(r'_{2,}|＿{2,}|\(\s*\)|（\s*）')
QEND = re.compile(r'[？?]')
SPLIT = re.compile(r'([。；;！？!?\n．.])')


def py_frag_111(stem, ans, ana):
    return bool(FRAG.search(stem or ''))


def py_long_ans(stem, ans, ana):
    a = ans or ''
    return len(a) > 18 and bool(re.search(u'故答案为|解：|答：|解析|根据|本题', a))


R02_MARK = re.compile(u'【知识点】|【考点】|【分析】|【解答】|【详解】|【点睛】|【难度】|【专题】|【 标注】|【标注】')
R02_FOOT = re.compile(u'（解析版）|（学生版）|（含答案）')


def py_r02_hold(stem, ans, ana):
    """R02 复核口径：答案里还夹着标签行 / 整段推理，且不能安全截尾的，才算还有病。
    2026-12-10 处置后：能截的都截了（5,315 题）、纯标签没答案的已清（966 题），
    剩下的都是「标签夹在答案中间、后面还有正文」这种不能自动动的。"""
    a = (ans or '').strip()
    if not a:
        return False
    lines = [l for l in a.split('\n') if l.strip()]
    mark_lines = [l for l in lines if R02_MARK.search(l) or R02_FOOT.search(l)]
    if not mark_lines:
        return False
    # 标签行之后还有非标签正文 → 说明截尾会丢答案，属于要人看的那一类
    rest = [l for l in lines if not (R02_MARK.search(l) or R02_FOOT.search(l))]
    body_after = False
    idx = lines.index(mark_lines[0]) if mark_lines[0] in lines else 0
    for l in lines[idx + 1:] if idx + 1 <= len(lines) else []:
        if not (R02_MARK.search(l) or R02_FOOT.search(l)):
            body_after = True
            break
    # 标签行前面有无有效答案
    head = '\n'.join(lines[:idx])
    has_head = len(re.sub(u'[\\s．。；,、/：:（）()]', '', head)) > 0
    return body_after or not has_head


R3_PROC = re.compile(u'解：|答：|故答案为|证明：|分析：')
R3_QEND = re.compile(u'求[^。？?]{0,30}[？?。]|证明[^。]{0,30}。|计算[^。]{0,30}。|说明理由|写出[^。]{0,20}')
R3_HOLE = re.compile(u'：\\s*。|答案\\s*：\\s*。')
R3_PAGE = re.compile(u'我会判|我会选|我会算|我会填|火眼金睛|用心分析|动脑思考|看准题目|快乐填空')


def py_qtype_wrong(stem, ans, ana):
    s = stem or ''
    if BLANK.search(s):
        return False
    tail = s.strip()[-30:]
    return bool(QEND.search(tail)) and py_long_ans(stem, ans, ana)


def py_r03_exact(stem, ans, ana):
    """R03 精确口径（2026-12-10 定）：题干没有填空位 + 以问句结尾 + 答案是一整段过程。
    多两个闸：答案里的「是： 。」空档（公式全在图里）、答案混进整卷栏目词 —— 这两类改题型没用。"""
    s, a = stem or '', ans or ''
    if BLANK.search(s):
        return False
    if not R3_PROC.search(a):
        return False
    if not R3_QEND.search(s.strip()[-60:]):
        return False
    if R3_HOLE.search(a) or R3_PAGE.search(a):
        return False
    return True


def py_ana_dup(stem, ans, ana):
    t = ana or ''
    if len(t) < 40:
        return False
    parts = SPLIT.split(t)
    seen, dups = set(), 0
    for k in range(0, len(parts) - 1, 2):
        s = parts[k].strip()
        if len(s) >= 12:
            if s in seen:
                dups += 1
            else:
                seen.add(s)
    return dups > 0


def py_junk_stem(stem, ans, ana):
    return bool(re.search(u'答题区域|答案无效|密封线|装订线|条形码粘贴|此卷只装订', stem or ''))


R05_SENTS = [re.compile(p) for p in (
    u'^\\s*\\d?[．.、]?\\s*答卷前.*$', u'^\\s*\\d?[．.、]?\\s*答题前.*条形码.*$',
    u'^\\s*\\d?[．.、]?\\s*答题前.*答题卡.*$', u'^.*回答第[Ⅰ1一]卷时.*涂黑.*$',
    u'^.*回答选择题时.*涂黑.*$', u'^.*答选择题时.*涂黑.*$', u'^.*选出每小题答案后.*涂黑.*$',
    u'^\\s*非选择题.*作答.*$', u'^\\s*第[Ⅰ1一]卷必须用.*$', u'^.*请在各题目的答题区域内作答.*$',
    u'^.*请按题号顺序.*答题区域.*$', u'^.*超出.{0,8}答题区.{0,8}(书写|作答)?的答案无效.*$',
    u'^.*超出黑色矩形边框.{0,12}无效.*$', u'^\\s*使用答题纸时.*$',
    u'^\\s*所有试题的答案均填写在题卡上.*$', u'^.*答案写在(试卷|试题卷|题卷)上无效.*$',
    u'^\\s*作答选考题时.*$', u'^\\s*(密封线|装订线|此卷只装订).*$',
    u'^\\s*非\\s*答\\s*题\\s*区.*$', u'^\\s*请保持条形码.*$')]
R05_QWORD = re.compile(u'（[1-9]）|\\([1-9]\\)|[①②③④⑤⑥]|\\?|？|∠|求[证解]|证明|计算|如图|下列|已知')


def py_notice_line(stem, ans, ana):
    """R05 新口径（2026-12-10 定）：只看「整行就是卷首/页脚须知句式」。
    泛「答题区域」三个字不算——「请将答案填在答题区域」是原题自带的话。
    另外只报在池题（SQL 已加 pickable=1），已出池的不再重复报。"""
    for line in (stem or '').split('\n'):
        core = line.strip()
        if not core or R05_QWORD.search(core):
            continue
        for p in R05_SENTS:
            m = p.match(core)
            if m and len(m.group(0)) >= len(core) * 0.85:
                return True
    return False


R07_TAIL = re.compile(u'(（\\s*）|\\(\\s*\\)|（\\s*　\\s*）)\\s*[．.。]?\\s*$')
R07_ONE = re.compile(u'^[ABCD]$')
R07_SEL = re.compile(u'下列|以下|说法|正确|错误|属于|不属于|符合|不符合|可以是|可能是|是（|能（')
R07_IMG = re.compile(u'【IMG:[^】]*】')


def py_r07_tail(stem, ans, ana):
    """R07 新口径（2026-12-11 定）：题干以「（）」收尾、库里没有选项、答案却是单个 A/B/C/D。

    为什么这么收窄：全库 14,748 条「尾部括号 + 无选项」里，8,358 条是判断题（答案 √/×，括号是让学生写对错），
    5,706 条是填空题（括号是填空位），这些都不是病。只有「答案是 A/B/C/D」才说明这是选择题、
    选项在原卷里是图、解析器没抓到。加选择疑问词再收一道，避免把「计算：（a+b）÷（）」误判。"""
    a = (ans or '').strip()
    if not R07_ONE.match(a):
        return False
    s = (stem or '').rstrip()
    s = re.sub(u'[．.。；;：:、\\s]+$', '', s)
    m = R07_TAIL.search(s)
    if not m:
        return False
    head = s[:m.start()]
    if len(re.sub(u'\\s', '', R07_IMG.sub('', head))) < 6:
        return False
    return bool(R07_SEL.search(head))


def py_r09_stem_onlyopt(stem, ans, ana):
    """题干整段就是 A./B./C./D.，真题干没抓进来（全库 23 条，漏判 0 误判 0）"""
    if not stem:
        return False
    st = stem.replace('\r', '').strip()
    return bool(re.match(r'A\s*[.．、][^\n]*\n\s*B\s*[.．、][^\n]*\n\s*C\s*[.．、]', st))


def py_always(stem, ans, ana):
    """SQL 粗筛即判据（如 opts_bad=1 这类已由解析器打过标记的）"""
    return True


RULES = [
    ('R01', '题干上标/分数碎片', 'PDF 抽取把上下标压成单数字连排，题干出现「1 1 1 1」这类孤立碎片',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE stem LIKE '%1 1 1%'", 'py_frag_111',
     '几何重建已实现（textkit._rows_rich），默认关；复合公式建议改裁图',
     '2026-12-11 分批处置：可确定性还原的 155 条按「A B C + 1 1 1」贴回 A₁B₁C₁；'
     '无法文本还原的 551 条出池（在池 307）打 issue_r01_frag，等版面几何重建回补；'
     '其余为表格数字或误伤，保留。闸门 r01_frag 已接入库'),
    ('R02', '答案混入解析', 'answer 里夹着【知识点】/【考点】标签行、或整段推理，判分时答案不可读',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE has_answer=1 AND ("
     "answer LIKE '%【知识点】%' OR answer LIKE '%【考点】%' OR answer LIKE '%【 标注】%' "
     "OR answer LIKE '%（解析版）%' OR answer LIKE '%（学生版）%' "
     "OR answer LIKE '%解：%' OR answer LIKE '%答：%')", 'py_r02_hold',
     '截标签尾 / 无答案的清空并入解析 / 无结论的出池',
     '2026-12-11 清零在池（处理 441 题：保留答案本体 200 / 从解析抽回 94 / 清空待补 147 / 单条 1），'
     '余 354 题为此前已出池的历史题，不影响抽题'),
    ('R03', '题型判错（fill↔solve）', '题干没有填空位、以问句结尾，答案却是一整段解题过程（fill 自动判分永远判错）',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE qtype IN ('fill','judge') "
     "AND has_answer=1 AND LENGTH(answer)>18", 'py_r03_exact',
     'qtype 改 solve（主观题由老师判）', '已执行 52 题，余量 0'),
    ('R04', '解析句级重复', '同一段解析里 ≥12 字的句子重复出现',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE LENGTH(analysis)>=40", 'py_ana_dup',
     '句级去重，保留首次', '已执行 46,987 题'),
    ('R05', '题干混入答题卡说明', '页脚/装订线/答题区域提示整行落进题干（只算在池题）',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE pickable=1 AND ("
     "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
     "OR stem LIKE '%装订线%' OR stem LIKE '%条形码%' OR stem LIKE '%答卷前%' "
     "OR stem LIKE '%卷上无效%')", 'py_notice_line',
     '整行须知删掉；整题只剩须知的出池/删；题干丢了但解析还在的回原卷重解析', '已处置 460 题（删 200 / 删行 92 / 出池 168）'),
    ('R06', '题干图内含答案', '截图里带答案/解析，学生端可见',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE pickable=1 AND stem LIKE '%【IMG:%'",
     '@R06_题干图含答案_20261210.csv',
     '形态A裁图 / 形态B摘图（D240 已处置 712 题）', '图像级二段扫描（像素+OCR，脚本 _r06_scan.py）'),
    ('R07', '选择题丢选项（尾部括号）', '题干以「（）」收尾、库里没有选项，答案却是 A/B/C/D —— 选项在原卷里是图，解析器没抓到',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE "
     "(stem LIKE '%（）' OR stem LIKE '%()' OR stem LIKE '%（　）') "
     "AND (options IS NULL OR options='' OR options='[]')", 'py_r07_tail',
     '题干里串着 A–D 的切出来复位成 options；切不出的先出池，等整卷重解析', '判据 2026-12-11 建，30 题 / 21 在池'),
    ('R08', '坏选项', '选项少于 2 项、标签错位或塌缩',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE opts_bad=1", 'py_always',
     '按卷重解析', '已有标记字段（SQL 即判据）'),
    ('R09', '题干只剩选项', '题干整段就是 A./B./C./D.，真正的题干没抓进来，学生端看到的是四个选项',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE pickable=1 AND "
     "(stem LIKE 'A.%' OR stem LIKE 'A、%' OR stem LIKE 'A．%')", 'py_r09_stem_onlyopt',
     '出池（题干丢了没法用）；入库闸已拦（issue_gate R09）', '2026-12-11 清零 23 题（在池 16）'),
]
FILTERS = {'py_frag_111': py_frag_111, 'py_long_ans': py_long_ans, 'py_qtype_wrong': py_qtype_wrong,
           'py_ana_dup': py_ana_dup, 'py_junk_stem': py_junk_stem, 'py_always': py_always,
           'py_notice_line': py_notice_line, 'py_r07_tail': py_r07_tail,
           'py_r02_hold': py_r02_hold, 'py_r03_exact': py_r03_exact,
           'py_r09_stem_onlyopt': py_r09_stem_onlyopt}


def init():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS issue_registry(
        code TEXT PRIMARY KEY, name TEXT, desc TEXT, judge_sql TEXT, py_filter TEXT,
        fix_policy TEXT, status TEXT, last_count INTEGER, last_scan_at TEXT)""")
    for code, name, desc, sql, fn, fix, st in RULES:
        c.execute("INSERT OR REPLACE INTO issue_registry(code,name,desc,judge_sql,py_filter,fix_policy,status) "
                  "VALUES(?,?,?,?,?,?,?)", (code, name, desc, sql, fn or '', fix, st))
    c.commit()
    print('台账已登记 %d 类 -> issue_registry' % len(RULES))


def show():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    cols = [x[1] for x in c.execute('PRAGMA table_info(issue_registry)')]
    if 'last_pool' not in cols:
        c.execute('ALTER TABLE issue_registry ADD COLUMN last_pool INTEGER')
        c.commit()
    for r in c.execute('SELECT * FROM issue_registry ORDER BY code'):
        lp = r['last_pool'] if 'last_pool' in r.keys() else None
        pool = (u'在池 %s' % lp) if lp is not None else u'在池 —'
        print('%s %-18s 判据:%s 上次:%s（%s） 处置:%s' % (
            r['code'], r['name'], '有' if r['py_filter'] else '无',
            r['last_count'] if r['last_count'] is not None else '—', pool, r['status']))


def scan(codes):
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    out = []
    for code in codes:
        r = c.execute('SELECT * FROM issue_registry WHERE code=?', (code,)).fetchone()
        if not r:
            print('%s 不在台账' % code); continue
        if r['py_filter'] and r['py_filter'].startswith('@'):
            # 外部扫描器产物（图像级等，SQL 层判不了）
            fp = os.path.join(EXP, r['py_filter'][1:])
            if not os.path.exists(fp):
                print('%s %-18s 判据已建，但名单未生成：先跑 %s' % (code, r['name'], r['status']))
                continue
            with open(fp, encoding='utf-8-sig') as fh:
                rows = list(csv.DictReader(fh))
            # 名单是「扫描当时的候选」，处置过的题不该再算存量：出池（pickable=0）或已删的都剔掉
            ids = []
            for x in rows:
                try:
                    ids.append(int(float(x['题id'])))
                except Exception:
                    pass
            alive = set()
            for i in range(0, len(ids), 500):
                chunk = ids[i:i + 500]
                for q in c.execute('SELECT id FROM questions WHERE pickable=1 AND id IN (%s)'
                                   % ','.join(map(str, chunk))):
                    alive.add(q['id'])
            gone = len(set(ids)) - len(alive)
            rows = [x for x in rows if int(float(x['题id'])) in alive]
            nres = len({x['卷id'] for x in rows})
            print('%s %-18s 存量 %d 题 / %d 卷（名单 %s，已出池/已删 %d 条不计）'
                  % (code, r['name'], len(rows), nres, r['py_filter'][1:], gone))
            for x in rows[:4]:
                print('    #%s rid=%s %s' % (x['题id'], x['卷id'], (x.get('OCR片段') or x.get('题干尾') or '')[:60]))
            c.execute('UPDATE issue_registry SET last_count=?, last_scan_at=? WHERE code=?',
                      (len(rows), datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), code))
            samples = ';'.join(str(x['题id']) for x in rows[:5])
            for x in rows[:3]:
                out.append([code, r['name'], x['题id'], x['卷id'], len(rows), nres,
                            (x.get('题干尾') or '')[:80], r['fix_policy'], samples])
            continue
        if not r['py_filter'] or r['py_filter'] not in FILTERS:
            print('%s %-18s 判据未建，跳过' % (code, r['name'])); continue
        fn = FILTERS[r['py_filter']]
        rows = c.execute(r['judge_sql']).fetchall()
        hit = [x for x in rows if fn(x['stem'], x['answer'], x['analysis'])]
        nres = len({x['resource_id'] for x in hit})
        # 台账要区分「在池」和「已出池历史」：全部算进去永远显示没修完
        ids = [x['id'] for x in hit]
        n_pool = 0
        for i in range(0, len(ids), 500):
            chunk = ids[i:i + 500]
            n_pool += c.execute('SELECT count(*) FROM questions WHERE pickable=1 AND id IN (%s)'
                                % ','.join(map(str, chunk))).fetchone()[0]
        print('%s %-18s 在池 %d / 全库 %d（已出池 %d；粗筛 %d）'
              % (code, r['name'], n_pool, len(hit), len(hit) - n_pool, len(rows)))
        for x in hit[:4]:
            print('    #%d rid=%d %s' % (x['id'], x['resource_id'], (x['stem'] or '')[:60].replace('\n', ' ')))
        c.execute('UPDATE issue_registry SET last_count=?, last_pool=?, last_scan_at=? WHERE code=?',
                  (len(hit), n_pool, datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), code))
        samples = ';'.join(str(x['id']) for x in hit[:5])
        for x in hit[:3]:
            out.append([code, r['name'], x['id'], x['resource_id'], len(hit), nres,
                        (x['stem'] or '')[:80].replace('\n', ' '), r['fix_policy'], samples])
    c.commit()
    if out:
        fp = os.path.join(EXP, 'D18_病害台账扫描_%s.csv' % TODAY)
        with open(fp, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['病害码', '名称', '样例题', '卷', '同类题数', '涉及卷数', '题干摘要', '处置', '抽样'])
            w.writerows(out)
        print('\n-> %s' % fp)


if __name__ == '__main__':
    if '--init' in sys.argv:
        init()
    elif '--list' in sys.argv:
        show()
    elif '--scan' in sys.argv:
        arg = sys.argv[sys.argv.index('--scan') + 1]
        if arg == 'all':
            # 台账表是唯一事实源：后来登进表的病害类（R15/R16 等）也要一起扫
            codes = [x[0] for x in sqlite3.connect(DB).execute(
                'SELECT code FROM issue_registry ORDER BY code')]
        else:
            codes = [arg]
        scan(codes)
    else:
        print(__doc__)
