# -*- coding: utf-8 -*-
"""D264：按「优化版提示词」跑同一批 20 卷数学试卷（全程不写库）

规则落地：
  一、卷型四分类：标准试卷 / 答案卷 / 非试卷（讲义·知识清单·答题卡）/ 多份合集
  二、答案来源三级：卷内答案段（取最后一个命中）→ 同目录同名答案文件 → 待补
  三、题号-答案严格对应：偏移必须恒定、题号不缺不重，否则整卷不回填（sequence_unverified）
  四、原卷对照：逐题 cov<0.60 判对不上；整卷可对上 <60% 判 unverified；合集只在段内对照
  五、与库对比：题干不同 / 答案不同 / 选项不同 / 仅新解析有 / 仅库里有
  六、输出：每卷一行 + 逐题差异明细 + 三档结论（可入库 / 需确认 / 不入库）
"""
import sys, os, re, sqlite3, json, time, csv, difflib, glob

sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, origcheck as OC, textkit, map_paper as MP

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
EXP = os.path.join(ROOT, 'data', 'export')
TMP = os.path.join(ROOT, 'data', 'media', '_d264tmp')
os.makedirs(TMP, exist_ok=True)
os.makedirs(EXP, exist_ok=True)
P.MEDIA_DIR = TMP

RIDS = [734845, 736336, 737554, 732928, 7458, 53658, 733195, 45523, 25278, 18128,
        732534, 735004, 16062, 56788, 732426, 56718, 27633, 6258, 6259, 6256]

ANS_WORD = re.compile(r'答案|解析|评分标准|参考答案|解析版|详解')
ANS_TAIL = re.compile(r'[（(【\[]?\s*(答案解析|参考答案|评分标准|答案|解析版|解析|原卷版|含答案|及解析|详解)\s*[）)】\]]?\s*$')
MARK = OC.MARK
NONPAPER = re.compile(r'讲义|知识清单|知识点|答题卡|答题纸|复习提纲|提纲|学案|教案|导学|笔记|手抄|手册|考点梳理|思维导图|教材|课本|目录|清单')
PAPER_WORD = re.compile(r'试卷|试题|测试|模拟|真题|联考|统考|期中|期末|单元|月考|专练|专项|练习')


def norm(s):
    if isinstance(s, (list, tuple, dict)):
        s = json.dumps(s, ensure_ascii=False)
    s = re.sub(r'【(?:IMG|FIG):[^】]+】', '', s or '')
    return re.sub(r'[\s\u3000\xa0]', '', s)


def core_of(fn):
    """核心名：剥掉答案/解析/原卷/学生版后缀，再剥「N页」这类页数标注"""
    b = os.path.splitext(os.path.basename(fn))[0]
    for _ in range(4):
        b2 = ANS_TAIL.sub('', b).strip()
        b2 = re.sub(r'[【\[（(]?\s*\d{1,3}\s*页\s*[】\]）)]?\s*$', '', b2).strip()
        if b2 == b:
            break
        b = b2
    return re.sub(r'[\s\-_（）()【】\[\]·+]+', '', b)


def digits_of(s):
    """名字里的数字（页数不算，否则「15页」「34页」会把原卷和解析版判成不同卷）"""
    s = re.sub(r'\d{1,3}\s*页', '', s or '')
    return sorted(re.findall(r'\d{1,4}', s))


def is_answer_name(name):
    b = os.path.splitext(os.path.basename(name or ''))[0]
    if re.search(r'[及与含带]\s*答案|含解析', b):
        return False
    if re.search(r'原卷版|原卷|学生版', b):
        return False
    if re.search(r'[（(【\[]\s*(答案解析|参考答案|评分标准|答案|解析版|解析)\s*[）)】\]]?\s*$', b):
        return True
    if re.search(r'解析|答案|评分标准|详解', b) and not PAPER_WORD.search(ANS_TAIL.sub('', b)):
        return True
    return False


def classify(name, is_ans_key, lines, qs, nums):
    """返回 (卷型, 说明)"""
    nm = os.path.basename(name or '')
    if is_ans_key or is_answer_name(nm):
        return 'answer', ''
    kw = NONPAPER.search(nm)
    if kw and not PAPER_WORD.search(nm):
        return 'nonpaper', '名称含「%s」' % kw.group(0)
    if kw and PAPER_WORD.search(nm):
        return 'nonpaper?', '名称含「%s」但也含试卷词' % kw.group(0)
    return 'paper', ''


def parse_ans(lines):
    """卷内答案抽取：题号→答案"""
    ans = {}
    for i, t in enumerate(lines):
        nums = re.findall(r'\d{1,3}', t or '')
        if len(nums) >= 5 and len(re.findall(r'\d{1,3}\s*[|｜]', t)) >= 5:
            nn = [int(x) for x in nums]
            if all(nn[k + 1] == nn[k] + 1 for k in range(len(nn) - 1)):
                for j in range(i + 1, min(i + 3, len(lines))):
                    a = re.findall(r'[A-D]\b', lines[j] or '')
                    if len(a) >= len(nn) - 1:
                        for k, v in enumerate(nn[:len(a)]):
                            ans.setdefault(v, a[k].upper())
                        break
    for n, ch in re.findall(r'(?<![\d.])(\d{1,3})\s*[.．、:：]\s*([A-D])(?![A-Za-z])', '\n'.join(lines)):
        ans.setdefault(int(n), ch.upper())
    cur = None
    for t in lines:
        t2 = (t or '').strip()
        m = re.match(r'^(?:例|【例）\s*)?(\d{1,3})\s*[．.、]', t2)
        if m:
            cur = int(m.group(1))
        if cur is None:
            continue
        a = re.search(r'【答案】\s*([A-D])|答案\s*[：:]\s*([A-D])|故选[：: ]?\s*([A-D])', t2)
        if a:
            ans.setdefault(cur, (a.group(1) or a.group(2) or a.group(3)).upper())
    return ans


def ans_from_lines(lines, tag=''):
    """答案来源①：卷内答案段（最后一个答案标题优先，其次答案区，最后逐题内嵌）"""
    if not lines:
        return {}, '无文本'
    idxs = [i for i, l in enumerate(lines) if P.ANS_HEAD.match((l or '').strip())]
    if idxs:
        d = parse_ans(lines[idxs[-1]:])
        if d:
            return d, '卷内答案段@行%d' % idxs[-1]
    try:
        i0 = P.detect_answer_start(lines)
    except Exception:
        i0 = None
    if i0 is not None:
        d = parse_ans(lines[i0:])
        if d:
            return d, '卷内答案区@行%d' % i0
    d = parse_ans(lines)
    if d:
        return d, '逐题内嵌'
    return {}, '卷内无答案'


def find_paper_of_answer(ans_path):
    d = os.path.dirname(ans_path)
    core = core_of(ans_path)
    if len(core) < 8 or not os.path.isdir(d):
        return None
    cands = []
    for fn in os.listdir(d):
        if not fn.lower().endswith(('.pdf', '.docx', '.doc')) or fn.startswith('~$'):
            continue
        if os.path.join(d, fn) == ans_path or is_answer_name(fn):
            continue
        c2 = core_of(fn)
        if c2 == core:
            cands.append((1.0, fn))
        elif digits_of(c2) == digits_of(core) and difflib.SequenceMatcher(None, core, c2).ratio() >= 0.96:
            cands.append((difflib.SequenceMatcher(None, core, c2).ratio(), fn))
    cands.sort(reverse=True)
    return os.path.join(d, cands[0][1]) if cands else None


def find_answer_files(paper_path):
    """答案来源②：同目录同名答案文件（核心名必须相同；年级/册次数字不同即排除）"""
    d = os.path.dirname(paper_path)
    core = core_of(paper_path)
    if not os.path.isdir(d):
        return []
    out = []
    for fn in os.listdir(d):
        if not fn.lower().endswith(('.pdf', '.docx', '.doc')) or fn.startswith('~$'):
            continue
        if os.path.join(d, fn) == paper_path or not is_answer_name(fn):
            continue
        c2 = core_of(fn)
        if c2 == core:
            out.append(os.path.join(d, fn))
        elif digits_of(c2) == digits_of(core) and difflib.SequenceMatcher(None, core, c2).ratio() >= 0.96:
            out.append(os.path.join(d, fn))
    return out


def nums_with_idx(lines):
    out = []
    for i, t in enumerate(lines or []):
        m = MARK.match((t or '').strip())
        if m:
            out.append((i, int(m.group(1))))
    return out


def seg_ranges(items, nlines):
    """按题号回环切段：返回 [(行起点, 行终点)]"""
    starts = [i for i, n in items if n == 1]
    if len(starts) < 2:
        return None
    ends = starts[1:] + [nlines]
    return list(zip(starts, ends))


def seg_split_qs(qs):
    """把题按『题号回环』分到各段，返回 [段题列表]"""
    segs, cur = [], []
    for q in qs:
        n = _qno(q)
        if n == 1 and cur:
            segs.append(cur)
            cur = []
        cur.append(q)
    if cur:
        segs.append(cur)
    return segs


def _qno(q):
    v = q.get('_num')
    if v is None:
        v = q.get('_paper_no')
    try:
        return int(v)
    except Exception:
        return None


def loop_points(qs, gap=5):
    """题号回环判据（v3）：同一题号二次出现且间距 >=gap 题 → 多份合集。
    返回 [(首次下标, 二次下标)]，每个题号只记一次回环（否则密集回环会把段切成每题一段）。"""
    first, done, pts = {}, set(), []
    for i, q in enumerate(qs):
        n = _qno(q)
        if n is None:
            continue
        if n in first and n not in done and i - first[n] >= gap:
            pts.append((first[n], i))
            done.add(n)
        elif n not in first:
            first[n] = i
    return pts


def seg_split_by_loops(qs, pts):
    """按回环点切段：相邻题号的第二次出现属于同一段起点（题号1,2,3 连着重排），合并成一个切点"""
    bs = sorted({b for a, b in pts})
    cuts = [0]
    for b in bs:
        if b > cuts[-1] + 3:
            cuts.append(b)
    cuts.append(len(qs))
    return [qs[cuts[k]:cuts[k + 1]] for k in range(len(cuts) - 1)]


def shadow_dedup(qs):
    """影子二次合并（只在本轮内存里做，不改 parser、不入库）

    判据很硬：后一条在原卷对照里 cov<0.5（卷面题目区找不到它），且题干前 12 字与前面某题
    完全相同 → 它是答案区/解析区对同一题的重述，不是新题。合并时把答案/解析搬到前一条。
    只所以需要这一步：parser._merge_paper_dup 的判重键是「前 40 字 + 长度≥16」，
    短题干（"16的平方根是（）" 11 字）和截断题面（"若0 < x"）都过不了，会留成重复题。
    """
    keep, seen, n = [], {}, 0
    for q in qs:
        k = norm(q.get('stem'))[:12]
        if len(k) >= 6 and k in seen and (q.get('_cov') or 0) < 0.5:
            prev = seen[k]
            if not (prev.get('answer') or '').strip() and (q.get('answer') or '').strip():
                prev['answer'] = q['answer']
                prev['has_answer'] = True
            if not (prev.get('analysis') or '').strip() and (q.get('analysis') or '').strip():
                prev['analysis'] = q['analysis']
            for fn in (q.get('images') or []):
                if fn not in prev.setdefault('images', []):
                    prev['images'].append(fn)
            n += 1
            continue
        if len(k) >= 6:
            seen.setdefault(k, q)
        keep.append(q)
    for i, q in enumerate(keep, 1):
        q['seq'] = i
    return keep, n


def strict_map(qs):
    """严格一一对应：题号不缺不重、偏移恒定。返回 (等级, 偏移, 说明)"""
    if not qs:
        return 'noblocks', 0, '无题'
    nos = [_qno(q) for q in qs]
    miss = sum(1 for n in nos if n is None)
    if miss:
        return 'unverified', 0, '题号缺失%d/%d题' % (miss, len(nos))
    dup = len(nos) - len(set(nos))
    if dup:
        return 'unverified', 0, '题号重复%d处' % dup
    offs = {n - (i + 1) for i, n in enumerate(nos)}
    if len(offs) > 1:
        return 'unverified', 0, '偏移不一致%s' % (sorted(offs)[:4],)
    return 'strict', list(offs)[0], '偏移%+d' % list(offs)[0]


def fill_answers(qs, amap, tag, min_hit=0.0):
    """按卷面题号精确回填（不按顺序、不跨题借）。返回 (有效条数, 命中率, 拒填清单)"""
    if not amap:
        return 0, 0.0, []
    nos = [_qno(q) for q in qs]
    hit = len([n for n in nos if n is not None and n in amap]) / max(1, len(nos))
    if hit < min_hit:
        return 0, hit, []
    n, rejects = 0, []
    for q in qs:
        pn = _qno(q)
        if pn is None or pn not in amap:
            continue
        if (q.get('answer') or '').strip():
            continue
        v = amap[pn]
        why = dirty_answer(v, q.get('stem'), q.get('qtype'))
        if why:
            q['_ans_dirty'] = why
            rejects.append((pn, (q.get('stem') or '')[:30], v, why))
            continue
        q['answer'] = v
        q['has_answer'] = True
        q['_ans_src'] = tag
        n += 1
    return n, hit, rejects


def page_count(path):
    """PDF 页数（非 PDF 或打不开返回 0），用于判「解析不足」"""
    try:
        import pymupdf
        d = pymupdf.open(path)
        n = d.page_count
        d.close()
        return n
    except Exception:
        return 0


def is_soft_bad(q):
    """原卷对不上但属于误判：长题干跨页、带图/公式图。单列「待人工核」，不算失配"""
    s = q.get('stem') or ''
    if re.search(r'【(?:IMG|FIG):', s):
        return True
    return len(re.sub(r'\s', '', s)) > 120


DIRTY = re.compile(r'【(?:IMG|FIG):')
ECHO_HEAD = re.compile(r'^(计算|化简|解方程|解不等式|先化简|已知|如图|求|如果|若)')
SMALL_Q = re.compile(r'^（?[1-3]）?[．.、]?\s*（?[2-3]）?[．.、]?$')


def dirty_answer(a, stem='', qtype=''):
    """v3 七条硬判据（D264 事故后固化）。返回脏值原因，干净返回 ''。"""
    a = (a or '').strip()
    if not a:
        return ''
    s, na = norm(stem), norm(a)
    if DIRTY.search(a):
        return '图标记'
    if qtype in ('choice', 'multi') and not re.match(r'^[A-D]{1,4}$', na):
        return '选择题答案非A-D'
    # 整卷答案表：A-D 连写 5 个以上，或 3 连写且整条很长；ABC/BCD 是多选题答案，放行
    if re.search(r'[A-D]{5,}', na) or (re.search(r'[A-D]{3,}', na) and len(na) > 12):
        return '整卷答案表'
    if len(re.findall(r'[√✓✗]', na)) >= 3:
        return '整卷答案表'
    # 答案块内出现题干前 12 字 = 答案区把题干重排，整块不取
    if len(na) >= 6 and len(s) >= 6 and na[:12] == s[:12]:
        return '题干回显'
    if len(na) >= 10 and len(s) >= 10 and s[:10] in na and len(na) < len(s[:10]) * 3:
        return '含题干前10字'
    m = ECHO_HEAD.match(na)
    if m:
        return '以「%s」开头' % m.group(1)
    if len(na) == 1 and na in ('培', '思', '优', '勤', '学', '练', '金', '榜', '题', '库', '版', '权'):
        return '页眉单字'
    if SMALL_Q.match(na):
        return '纯小问编号'
    # 小问空壳：至少两个（N）标记却都没有值；含数字/字母/「见解析」的多空答案放行
    if len(re.findall(r'（[1-9ⅰ-ⅹ]）', na)) >= 2:
        rest = re.sub(r'（[1-9ⅰ-ⅹ]）[．.、]?', '', na)
        if not re.search(r'[0-9A-Za-z]', rest) \
                and not re.search(r'见解析|图略|略', rest) \
                and len(re.findall(r'[\u4e00-\u9fa5]', rest)) < 4 and len(rest) < 12:
            return '小问空壳'
    if re.search(r'(?:最大值|最小值|值为|等于|答案)\s*[，,]', na):
        return '小问缺值'
    # 括号只数全角：数学里 [2,+∞) 左右括号本来不对称
    if na.count('（') != na.count('）'):
        return '括号不闭合'
    # 以题号开头只认「纯编号 / 编号+编号」：2.85、1.4 h 是真题答案，不能当题号
    if re.match(r'^\d{1,3}\s*[．.、]\s*$', na) or re.match(r'^\d{1,3}\s*[．.、]\s*\d{1,3}\s*[．.、](?!\d)', na):
        return '以题号开头'
    # 超长只看「带解题过程标记」：多小问 60–120 字、语文整段答案都是真答案
    if len(na) > 60 and re.search(r'(?:解\s*[:：]|∵|∴|故选|答\s*[:：]|证明\s*[:：]|【分析】|【详解】|【解答】)', na):
        return '超长含过程%d字' % len(na)
    return ''


def paper_cov(lines, qs):
    """原卷对照：逐题覆盖率 + 整卷判定。返回 (verdict, 硬失配数, 对上率, 待人工核数)"""
    blocks = OC.paper_blocks(lines or [])
    if len(blocks) < 3:
        for q in qs:
            q['_cov'] = 0.0
            q['_soft'] = False
        return 'noblocks', 0, 0.0, 0
    pairs = MP.align(qs, blocks)
    cov = {id(q): (n, c) for q, n, c in pairs}
    hard = soft = 0
    for q in qs:
        n, c = cov.get(id(q), (None, 0.0))
        q['_paper_no'], q['_cov'] = n, c
        q['_soft'] = False
        if c < OC.MINCOV:
            # 只有「完全找不到」才算误判候选；cov 0.1~0.5 是真串题，不洗白
            if c < 0.10 and is_soft_bad(q):
                q['_soft'] = True
                soft += 1
            else:
                hard += 1
    ratio = (len(qs) - hard) / max(1, len(qs))
    # 待人工核占比过高 = 整卷结构性问题（双栏/答案区错位），不能用误判解释，直接判 fail
    if soft > len(qs) * 0.30:
        return 'fail', hard, ratio, soft
    if ratio < OC.MIN_PAPER_RATIO:
        return 'fail', hard, ratio, soft
    if hard:
        return 'few_bad', hard, ratio, soft
    return 'ok', hard, ratio, soft


def diff_bank(rid, qs, bank_rid=None):
    """与库对比。bank_rid：答案卷配对到原卷后，库里若有该原卷资源，就跟原卷的题比，而不是跟答案卷的题比"""
    br = bank_rid or rid
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    bank = [dict(x) for x in con.execute(
        'SELECT id,seq,stem,answer,options FROM questions WHERE resource_id=? ORDER BY seq,id', (br,))]
    con.close()
    idx = {}
    for b in bank:
        idx.setdefault(norm(b['stem'])[:30], b)
    rows, used = [], set()
    for q in qs:
        k = norm(q.get('stem'))[:30]
        b = idx.get(k)
        if b is None or b['id'] in used:
            b = None
            for c in bank:
                if c['id'] not in used and difflib.SequenceMatcher(None, k, norm(c['stem'])[:30]).ratio() >= 0.85:
                    b = c
                    break
        if b is None:
            rows.append((rid, q.get('seq'), _qno(q), '', '仅新解析有',
                         (q.get('stem') or '')[:44], (q.get('answer') or '')[:12],
                         q.get('_ans_src') or '', '', '', q.get('_ans_dirty') or ''))
            continue
        used.add(b['id'])
        sim = difflib.SequenceMatcher(None, norm(q.get('stem')), norm(b['stem'])).ratio()
        kinds = []
        if sim < 0.80:
            kinds.append('题干不同(%.2f)' % sim)
        if (q.get('answer') or '').strip() != (b['answer'] or '').strip():
            kinds.append('答案不同')
        if norm(q.get('options')) and norm(b['options']) and \
                difflib.SequenceMatcher(None, norm(q.get('options')), norm(b['options'])).ratio() < 0.8:
            kinds.append('选项不同')
        if kinds:
            rows.append((rid, q.get('seq'), _qno(q), '%.2f' % sim, '；'.join(kinds),
                         (q.get('stem') or '')[:44], (q.get('answer') or '')[:12],
                         q.get('_ans_src') or '',
                         (b['stem'] or '')[:44], (b['answer'] or '')[:12],
                         q.get('_ans_dirty') or ''))
    for b in [x for x in bank if x['id'] not in used][:20]:
        rows.append((rid, '', '', '0.00', '仅库里有', '', '', '',
                     (b['stem'] or '')[:44], (b['answer'] or '')[:12], ''))
    return rows, len(bank)


def three_tier(kind, is_ans_res, seqok, verdict, ndiff, ratio, short=False, why_extra=''):
    if kind in ('nonpaper', 'nonpaper?'):
        return '不入库', '非试卷（讲义/知识清单/答题卡），不参与题号对照'
    if kind == 'multi_unseg':
        return '不入库', '多份合集切不出段边界，按题号唯一对照会整卷错位'
    if short:
        return '需我确认', '解析不足（%s），建议先重解再对比' % (why_extra or '题数偏少')
    if is_ans_res:
        return '不入库', '答案源，不单独入库（其答案用于回填原卷）'
    if verdict == 'fail':
        if why_extra:
            return '不入库', '原卷对照不达标：%s' % why_extra
        return '不入库', '原卷对照仅%d%%可对上，低于60%%' % round(ratio * 100)
    if verdict == 'noblocks':
        return '需我确认', '原卷切不出题号（可能无编号/扫描版）'
    if seqok == 'strict' and ndiff == 0 and verdict == 'ok':
        return '可入库', '序号严格 + 对照全对 + 与库零差异'
    return '需我确认', ('差异%d条，需逐条看' % ndiff) if ndiff else '序号/对照未全通过'


def main():
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    rep, detail, dry, ansok = [], [], [], []
    t0 = time.time()

    # 本批已入库的题数（D264 写入 66 道）：判「新题<库80%」时必须扣掉，否则已入库的卷会被误判解析不足
    pre_add = {}
    try:
        bk = sorted(glob.glob(os.path.join(ROOT, 'data', 'backup', 'D264_入库_*.json')))
        if bk:
            bb = json.load(open(bk[-1], encoding='utf-8'))
            for x in bb['new']:
                pre_add[x['rid']] = pre_add.get(x['rid'], 0) + 1
    except Exception as e:
        print('读入库备份失败 %s' % e)

    for rid in RIDS:
        v = con.execute('SELECT id,name,path,subject,ext,is_answer_key,question_count FROM resources WHERE id=?',
                        (rid,)).fetchone()
        if not v:
            print('%-6s 资源不存在' % rid)
            continue
        nm, path = v['name'], v['path']
        is_ans_res = bool(v['is_answer_key']) or is_answer_name(nm)
        tgt = dict(v)
        apath = path
        note = ''
        if is_ans_res:
            p2 = find_paper_of_answer(path)
            if p2:
                tgt['path'] = p2
                tgt['name'] = os.path.basename(p2)
                note = '答案卷配对原卷：%s' % os.path.basename(p2)[:26]
            else:
                note = '答案卷未找到原卷'

        try:
            res = P.parse_resource(dict(tgt))
            st, qs, msg = res[0], res[1], res[2]
        except Exception as e:
            print('%-6s 解析失败 %s' % (rid, str(e)[:50]))
            continue

        subsup = any(k in (v['subject'] or '') for k in ('化学', '科学', '物理'))
        try:
            lines, _ = textkit.extract_text_lines(tgt['path'], TMP, 'd264_%d' % rid, subsup=subsup)
        except Exception as e:
            lines = []
            note += ' 读卷失败:%s' % str(e)[:20]

        items = nums_with_idx(lines)
        kind, kmsg = classify(nm, v['is_answer_key'], lines, qs, items)
        if is_ans_res and tgt['path'] == apath:
            # 名字像答案卷但没配上原卷：降级按试卷处理（它可能本身就是「试卷＋解析」同文件）
            kind = 'paper'
            note += ' 疑似答案卷但未配对原卷，按试卷处理'

        # 先算一次原卷对照拿到 _cov，再做影子二次合并（合并判据要用 cov）
        vd0, nb0, r0, ns0 = 'noblocks', 0, 0.0, 0
        nshadow = 0
        if kind not in ('nonpaper', 'nonpaper?'):
            vd0, nb0, r0, ns0 = paper_cov(lines, qs)
            qs, nshadow = shadow_dedup(qs)
            if nshadow:
                note += ' 影子二次合并%d条(答案区重复，未改parser)' % nshadow

        # 多份合集检测（v3：判据是题号回环，不是「题号重复」）
        ranges = seg_ranges(items, len(lines))
        loops, segs2, multi_ok = [], [], False
        nseg = 0
        if kind == 'paper' and len(qs) >= 8:
            loops = loop_points(qs)
        if loops:
            segs2 = seg_split_by_loops(qs, loops)
            if len(segs2) >= 2 and min(len(s) for s in segs2) >= 8:
                kind = 'multi'
                nseg = len(segs2)
                multi_ok = bool(ranges and len(ranges) == nseg)
                if multi_ok:
                    note += ' 题号回环%d处→%d段(段内独立编号)' % (len(loops), nseg)
                else:
                    kind = 'multi_unseg'
                    note += ' 题号回环%d处→%d段，切不出行边界，判 multi_unsegmented' % (len(loops), nseg)
            else:
                kind = 'multi_unseg'
                note += ' 题号回环%d处但段不齐(最少%d题/段)，判 multi_unsegmented' % (
                    len(loops), min(len(s) for s in segs2) if segs2 else 0)

        # ---------- 对照 ----------
        verdict, nbad, ratio, nsoft = None, 0, 0.0, 0
        if kind in ('nonpaper', 'nonpaper?'):
            verdict, nbad, ratio = 'nonpaper', len(qs), 0.0
            for q in qs:
                q['_cov'] = 0.0
                q['_soft'] = False
        elif kind == 'multi':
            for k, seg in enumerate(segs2):
                a, b = ranges[k]
                vd, bad, rr, soft = paper_cov(lines[a:b], seg)
                nbad += bad
                nsoft += soft
                if k == 0:
                    verdict = vd
            ratio = (len(qs) - nbad) / max(1, len(qs))
            verdict = 'multi_paper' if ratio >= OC.MIN_PAPER_RATIO else 'fail'
        elif kind == 'multi_unseg':
            verdict, nbad, ratio, nsoft = 'multi_unseg', len(qs), 0.0, 0
            for q in qs:
                q['_cov'], q['_soft'] = 0.0, False
        else:
            if nshadow:
                verdict, nbad, ratio, nsoft = paper_cov(lines, qs)
            else:
                verdict, nbad, ratio, nsoft = vd0, nb0, r0, ns0

        # ---------- 答案来源 ----------
        amap, asrc = {}, '待补'
        if kind not in ('nonpaper', 'nonpaper?'):
            if is_ans_res:
                if tgt['path'] != apath:
                    try:
                        alines, _ = textkit.extract_text_lines(apath, TMP, 'd264a_%d' % rid, subsup=subsup)
                        amap, asrc = ans_from_lines(alines)
                    except Exception as e:
                        asrc = '答案卷抽取失败:%s' % str(e)[:16]
                else:
                    asrc = '答案卷未找到原卷'
            else:
                amap, asrc = ans_from_lines(lines)
                if not amap:
                    cands = find_answer_files(path)
                    if cands:
                        try:
                            alines, _ = textkit.extract_text_lines(cands[0], TMP, 'd264b_%d' % rid, subsup=subsup)
                            amap, s2 = ans_from_lines(alines)
                            if amap:
                                asrc = '同目录:' + os.path.basename(cands[0])[:22]
                            else:
                                asrc = '同目录文件无答案'
                        except Exception as e:
                            asrc = '同目录读取失败:%s' % str(e)[:16]
                    else:
                        asrc = '待补（无卷内答案、同目录无同名答案）'

        # ---------- 严格校验 + 回填（v3：dry run 逐条留痕，评审后再落）----------
        nfill, ncand, rejects = 0, 0, []
        if kind == 'multi':
            seqok_list = []
            for k, seg in enumerate(segs2):
                sok, off, smsg = strict_map(seg)
                seqok_list.append(sok)
                if sok != 'strict':
                    continue
                a, b = ranges[k]
                amap_seg, _s = ans_from_lines(lines[a:b]) if not is_ans_res else ({}, '')
                if amap_seg:
                    ncand += len(amap_seg)
                    n, hit, rj = fill_answers(seg, amap_seg, '段内答案', min_hit=0.6)
                    nfill += n
                    rejects += [((k + 1, r[0]),) + r[1:] for r in rj]
            seqok = 'strict' if seqok_list and all(x == 'strict' for x in seqok_list) else 'unverified'
            off, smsg = 0, '合集%d段，段内%s' % (len(segs2), seqok)
        elif kind == 'multi_unseg':
            seqok, off, smsg = 'n/a', 0, '合集未分段，不校验'
            note += ' 合集切不出段边界，不回填'
        else:
            seqok, off, smsg = strict_map(qs)
            if seqok == 'strict' and amap:
                ncand = len(amap)
                nfill, _hit, rj = fill_answers(qs, amap, asrc.replace('@行', '@'))
                rejects += rj
            elif amap and seqok != 'strict':
                ncand = len(amap)
                note += ' 序号未严格对应(%s)，答案全部不回填' % smsg
            elif not amap:
                note += ' 无答案可回填'

        # ---------- 与库对比 ----------
        bank_rid = rid
        if is_ans_res and tgt['path'] != apath:
            r2 = con.execute('SELECT id FROM resources WHERE path=? AND id<>?', (tgt['path'], rid)).fetchone()
            if r2:
                bank_rid = r2['id']
                note += ' 对比对象=库里原卷#%d' % bank_rid
            else:
                note += ' 库里无该原卷，无对比基准'
        nbank = con.execute('SELECT COUNT(*) c FROM questions WHERE resource_id=?', (bank_rid,)).fetchone()['c']
        nbank_old = max(0, nbank - pre_add.get(bank_rid, 0))  # 扣掉本批已入库的题，回到入库前基数
        pages = page_count(tgt['path'])
        page_avg = (len(qs) / pages) if pages else 0.0
        nmatch = len(qs) - nbad - nsoft
        short_why = ''
        if kind in ('nonpaper', 'nonpaper?', 'multi_unseg'):
            pass
        elif pages >= 10 and len(qs) < 8:
            short_why = '页数%d但只出%d题' % (pages, len(qs))
        elif pages >= 10 and nbank_old and len(qs) < 0.8 * nbank_old:
            short_why = '新题%d<库题%d的80%%' % (len(qs), nbank_old)
        elif pages >= 20 and page_avg < 1.0:
            short_why = '页均%.1f题<1.0(页数%d)' % (page_avg, pages)
        elif nbank_old >= 10 and nmatch < 8:
            short_why = '绝对匹配%d<8' % nmatch
        short = bool(short_why)
        # 合并过头：影子合并吃掉很多题又低于库题 80%，防止把不同题错并成一道
        overmerge = bool(nshadow >= 5 and nbank_old and len(qs) < 0.8 * nbank_old and not short)
        if overmerge:
            note += ' 合并过头?（合并%d条，新%d<库%d）需抽5题复核' % (nshadow, len(qs), nbank_old)
        if kind in ('nonpaper', 'nonpaper?'):
            drow = []
        elif kind == 'multi_unseg':
            drow = []
            note += ' 合集未分段，不做差异对比'
        elif short:
            drow = []
            note += ' 解析不足(%s)，未进入差异对比' % short_why
        else:
            drow, _nb = diff_bank(rid, qs, bank_rid)
        na = sum(1 for q in qs if (q.get('answer') or '').strip())
        ndirty = len(rejects)
        if ndirty:
            note += ' 脏答案拒填%d条(%s)' % (ndirty, '；'.join(sorted({r[-1] for r in rejects})[:3]))
        why_extra = ''
        if verdict == 'fail' and ratio >= OC.MIN_PAPER_RATIO:
            why_extra = '待人工核%d/%d超30%%' % (nsoft, len(qs))
        if is_ans_res and tgt['path'] == apath:
            tier, why = '需我确认', '疑似答案卷未配到原卷，已按试卷解析，卷型需人工确认'
        else:
            tier, why = three_tier(kind, False, seqok, verdict, len(drow), ratio, short,
                                  why_extra or short_why)
            if is_ans_res:
                why += '（经答案卷驱动，结论针对原卷）'

        print('%-6s %-20s %-12s 段%-2d 序号%-11s 新%-3d 库%-3d 页均%.1f 答%-3d 候选%-3d 填%-2d 拒%-2d 对照%.0f%% 核%-2d %-11s 差异%-3d %s'
              % (rid, nm[:20], kind, nseg, seqok, len(qs), nbank, page_avg, na, ncand, nfill,
                 ndirty, ratio * 100, nsoft, verdict, len(drow), tier))
        if note:
            print('        %s' % note)

        for r in rejects:
            pn = r[0][1] if isinstance(r[0], tuple) else r[0]
            seg_no = r[0][0] if isinstance(r[0], tuple) else 0
            dry.append((rid, seg_no, pn, r[1], r[2], r[3]))
        for q in qs:
            if q.get('_ans_src'):
                ansok.append((rid, _qno(q), (q.get('stem') or '')[:30], q.get('answer'),
                              q.get('_ans_src')))

        rep.append({'rid': rid, 'name': nm, 'kind': kind, 'kmsg': kmsg, 'nseg': nseg,
                    'seqok': seqok, 'offset': smsg, 'newq': len(qs), 'bankq': nbank,
                    'asrc': asrc, 'filled': nfill, 'ncand': ncand, 'nreject': len(rejects),
                    'newans': na, 'nbad': nbad, 'soft': nsoft, 'pages': pages,
                    'pavg': round(page_avg, 2), 'short': short, 'short_why': short_why,
                    'overmerge': overmerge,
                    'ratio': round(ratio, 3), 'verdict': verdict, 'diff': len(drow),
                    'tier': tier, 'why': why, 'note': note})
        detail += drow

    ts = time.strftime('%Y%m%d_%H%M%S')
    p1 = os.path.join(EXP, 'D264v3_20卷报告_%s.csv' % ts)
    with open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '卷名', '卷型', '多份段数', '序号对应', '偏移', '新题数', '库题数',
                    '页数', '页均题数', '答案来源', '回填候选数', '回填有效数', '回填回滚数',
                    '新答案总数', '对不上', '待人工核', '对上率', '解析不足', '解析不足原因',
                    '合并过头', '判定', '结论', '原因', '差异条数', '备注'])
        for r in rep:
            w.writerow([r['rid'], r['name'], r['kind'], r['nseg'], r['seqok'], r['offset'],
                        r['newq'], r['bankq'], r['pages'], r['pavg'], r['asrc'],
                        r['ncand'], r['filled'], r['nreject'], r['newans'],
                        r['nbad'], r['soft'], r['ratio'], '是' if r['short'] else '否',
                        r['short_why'], '是' if r['overmerge'] else '否',
                        r['verdict'], r['tier'], r['why'], r['diff'], r['note']])

    # 补答案 dry run 清单（v3 要求：逐条打印，人工过了再落）
    p3 = os.path.join(EXP, 'D264v3_补答案清单_%s.txt' % ts)
    with open(p3, 'w', encoding='utf-8') as f:
        f.write('【回填有效】%d 条\n' % len(ansok))
        f.write('rid\t卷面题号\t题干前30\t回填答案\t来源\n')
        for x in ansok:
            f.write('%s\t%s\t%s\t%s\t%s\n' % x)
        f.write('\n【判脏拒填】%d 条\n' % len(dry))
        f.write('rid\t段\t卷面题号\t题干前30\t拟补值\t脏值原因\n')
        for x in dry:
            f.write('%s\t%s\t%s\t%s\t%s\t%s\n' % x)
    p2 = os.path.join(EXP, 'D264_差异明细_%s.csv' % ts)
    with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '新seq', '卷面题号', '相似度', '差异类型', '新解析题干', '新答案',
                    '新答案来源', '库题干', '库答案', '脏值原因'])
        for d in detail:
            w.writerow(d)

    print('\n合计 %d 卷 %d 题；严格 %d 卷；合集 %d 卷（未分段 %d）；可入库 %d / 需确认 %d / 不入库 %d'
          '；回填候选 %d / 有效 %d / 判脏 %d；差异 %d 条；%.0fs'
          % (len(rep), sum(r['newq'] for r in rep),
             sum(1 for r in rep if r['seqok'] == 'strict'),
             sum(1 for r in rep if r['kind'] == 'multi'),
             sum(1 for r in rep if r['kind'] == 'multi_unseg'),
             sum(1 for r in rep if r['tier'] == '可入库'),
             sum(1 for r in rep if r['tier'] == '需我确认'),
             sum(1 for r in rep if r['tier'] == '不入库'),
             sum(r['ncand'] for r in rep), sum(r['filled'] for r in rep), len(dry),
             len(detail), time.time() - t0))
    print(p1)
    print(p2)
    print(p3)


if __name__ == '__main__':
    main()
