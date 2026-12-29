# -*- coding: utf-8 -*-
"""试卷结构化解析：题干 / 选项 / 答案 / 解析 / 考点

支持两种答案排版：
1) 逐题 【答案】【考点】【分析】 区块（含“答案解析部分”标题）
2) 卷末“参考答案：”汇总表，如  一、1．3  1  2．前  上 / 二、1.B 2.C
"""
import os
import re

from config import MEDIA_DIR
import textkit
import knowledge
import qclean

NOISE = re.compile(
    r'(密封线|装订线|姓名[：:]|班级[：:]|考号|学号[：:]|学校[：:]|考试时间|满分值|注意事项|'
    r'绝密|内部资料|第\s*\d+\s*页|共\s*\d+\s*页|答题卡|请将答案|监考|考场号|座位号|'
    r'第[ⅠⅡⅢⅣ]\s*卷|客观题|主观题|的注释|题号\s*\|)')
TABLE_LINE = re.compile(r'^[^|]{0,6}\|\s*[^|]{0,2}\|')
SCORE_ROW = re.compile(r'^(题号|得分|评分|分数|总分)\s*\||\|?\s*(得分|评分)\s*\|?\s*$')

SEC_WORDS = ('选择题|单选题|多选题|不定项选择题|判断题|填空题|计算题|解答题|应用题|简答题|作图题|'
             '实验题|阅读题|阅读理解|作文|写作|综合题|材料题|其他题|解决问题|图形题|操作题|实践题|探究题')
SEC_NAME_RE = re.compile('(' + SEC_WORDS + ')')
SEC_PREFIX_RE = re.compile(r'^\s*(?:[一二三四五六七八九十]+\s*[、.．]|第[一二三四五六七八九十]+部分|第[ⅠⅡⅢ]\s*卷)')
# D406：答案只在同板块内合并（0=退回老行为，按序号 + 扁平兜底）
_D406 = os.environ.get('PARSE_SECD406', '1') != '0'
SECTION_TYPES = {
    '选择题': 'choice', '单选题': 'choice', '多选题': 'multi', '不定项选择题': 'multi',
    '判断题': 'judge', '填空题': 'fill', '计算题': 'solve', '解答题': 'solve',
    '应用题': 'solve', '简答题': 'solve', '作图题': 'solve', '实验题': 'solve',
    '阅读题': 'solve', '阅读理解': 'solve', '作文': 'solve', '写作': 'solve',
    '综合题': 'solve', '材料题': 'solve', '其他题': 'solve',
}
ANS_HEAD = re.compile(r'^\s*(答案解析部分|答案解析|答案与解析|参考答案[与及]?.{0,10}解析|参考答案及?评分标准|参考答案|答案部分|'
                      r'试卷答案|答案)\s*[:：]?\s*$')
NUM_LINE = re.compile(r'^\s*(\d{1,3})\s*[.、．]\s*(?![\d])(.*)$')
NUM_LOOSE = re.compile(r'^\s*(\d{1,3})\s*[.、．]\s*(.*)$')
# 答案区编号行：允许前置小节号「(三)」「三、」，如 "(三)15.承受磨难…"
ANS_NUM2 = re.compile(r'^\s*(?:[（(][一二三四五六七八九十]{0,3}[）)]\s*|[一二三四五六七八九十]{1,2}\s*[、．.]\s*)?(\d{1,2})\s*[.．、]\s*\S')
OPT_LINE = re.compile(r'^\s*([A-DＡ-Ｄ])\s*[.．、)）:：]\s*(.*)$')
# 「这是题目而不是答案」的信号：问号、作答要求词（D202 用来否决误判的答案区起点）
ASK_HINT = re.compile(r'[？?]|请(?:你|问|简要|结合|根据|简述|说明|分析|选出|将)|下列各|下列'
                      r'|试(?:分析|说明|简述|概括)|简述|概括|翻译|分别|为什么|怎样|如何')
# 答案区的铁证：成批出现答案/解析字样
ANS_MARK = re.compile(r'答案|解析|详解|点评')
# 短答案行：「24．B」「3. C」「12、D」——答案区最起码要有几条这种
SHORT_ANS = re.compile(u'\\d{1,3}\\s*[.．、]\\s*[A-DＡ-Ｄ](?=[\\s,，、;；。．)）]|$)')
# 选项标签：字母后面可能还夹着图片占位符，再跟标点（"B 【IMG:..】 ." 这种）
OPT_LABEL_RE = re.compile(r'([A-DＡ-Ｄ])\s*(?:【IMG:[^】]*】\s*){0,2}[．.、)）:：]\s*')
PRE_OK = set(' \u3000\t\n,，;；。．、：:（()）【】]%）')



# 选项尾巴：粘进来的大题标题 / 下一题 / 答案区（出现即切）
OPT_TAIL = re.compile(
    r'[一二三四五六七八九十]\s*[、．.]\s*\S{0,12}?[（(]\s*\d+\s*分'
    r'|[一二三四五六七八九十]\s*[、．.]\s*(?:仔细)?\s*(?:判一判|选一选|填一填|算一算|画一画|连一连|'
    r'做一做|想一想|我会|解决|操作|解比例|读数|写数)'
    r'|参考\s*答案|答案与解析|【答案】|【解析】|阅卷人'
    r'|[（(]\s*共\s*\d+\s*[小]?题'
    r'|(?:判一判|判断|选择|填空|计算|解答)\s*(?:【IMG:[^】]*】)?\s*题?\s*[。.]?\s*[（(]\s*\d+\s*分'
    r'|题\s*[。.]?\s*[（(]\s*\d+\s*分'
    r'|20\d{2}\s*年?\s*中考押题预测卷|中考押题预测卷|押题预测卷|终极密押|押题猜想|密押卷|押题卷'
    r'|(?<=[^\d\s])[\s\u3000]+\d{1,2}\s*[．.]\s*(?=[^\d\s])')


def _label_spans(s):
    """找出所有像“A．/B．/Ｃ）”的选项标签位置，返回 [(字母序号, 起, 止)]"""
    out = []
    for m in OPT_LABEL_RE.finditer(s):
        i = m.start()
        if i > 0 and s[i - 1] not in PRE_OK:
            continue
        ch = m.group(1)
        ch = chr(ord(ch) - 0xFEE0) if 'Ａ' <= ch <= 'Ｄ' else ch
        # 「A、B 是两个轻质泡沫小球」这类并列列举不是选项：顿号/逗号后面紧跟另一个选项字母，整段仍属题干。
        # 真选项的标签用的是「.．)）」或冒号，不会写成「A、B」连排。
        sep = s[i:m.end()]
        # 「( B  )」这种括号里印答案的形态不是选项标签：前后都是括号、中间只有字母。
        if i > 0 and s[:i].rstrip()[-1:] in (u'（', u'(') and sep.strip()[-1:] in (u'）', u')'):
            continue
        if '、' in sep or '，' in sep or ',' in sep:
            if re.match(r'\s*[A-DＡ-Ｄ]', s[m.end():m.end() + 4]):
                continue
        out.append(('ABCD'.index(ch), i, m.end()))
    return out
IMG_RE = re.compile(r'【IMG:([^】]+)】')
SUBQ_NORM = re.compile(r'【\s*小问\s*\d+\s*(详解|分析|解析|解答|点评|点睛)\s*】')
BLANK_RE = re.compile(r'（\s*）|\(\s*\)|＿+|____+|＿＿+')
# 试卷形态门（§76）：选项字母、填空线、题眼词——知识点汇编/答案汇编过不了
PAPER_HINT = re.compile(r'[A-DＡ-Ｄ]\s*[．.、)）]|＿＿+|____+|（\s*）|\(\s*\)|计算|求证|证明|解方程|下列|如图|画出|求\s?[a-zA-Z0-9]')
OPT_LINE = re.compile(r'(?m)^\s*[A-DＡ-Ｄ]\s*[．.、)）]')
# 注意：这里必须叫 ANS_ZONE，不能叫 ANS_HEAD——ANS_HEAD 在 34 行已定义给 detect_answer_start 用，
# 重名会把答案区判据整体替换成宽松版（"∵/∴"、"解："都算答案区起点），实测把 rid=735406 从 54 题砍到 28 题
ANS_ZONE = re.compile(r'^(参考答案|答案及答案|答案与解析|答案解析|答案|解答|解析)|^(解|答)\s*[:：]|^[（(]?解析[）)]?\s*[:：]|^(∵|∴)')
ANS_PAIR = re.compile(r'^\s*\d{1,3}\s*[．.、]\s*[^\s（(]{0,14}(?:\s\s|$|[，,])')
SCORE_TOTAL_RE = re.compile(r'共\s*(\d+)\s*题\s*[；;，,]?\s*(?:共)?\s*(\d+(?:\.\d+)?)\s*分')
PER_SCORE_RE = re.compile(r'每(?:小)?题\s*(\d+(?:\.\d+)?)\s*分')
DEFAULT_SCORE = {'choice': 2.0, 'multi': 3.0, 'judge': 1.0, 'fill': 2.0, 'solve': 6.0}
CN_NUM = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}


def norm_space(s):
    s = s.replace('\xa0', ' ').replace('\u3000', ' ')
    s = re.sub(r'[ \t]{2,}', ' ', s)
    return s.strip()


def clean_lines(lines):
    out = []
    for raw in lines:
        s = norm_space(raw)
        if not s:
            continue
        for piece in re.split(r'[\r\n]+', s):
            p = piece.strip()
            if not p:
                continue
            if NOISE.search(p) and len(p) < 60:
                continue
            if SCORE_ROW.match(p):
                continue
            if len(p) <= 2 and p in ('，。；、', '-', '·', '得分'):
                continue
            # “【IMG:x】 3.题干” 拆成两行，避免题号被图片前缀挡住
            mo = re.match(r'^((?:【IMG:[^】]+】\s*)+)(\d{1,2}\s*[.、．]\s*\S.*)$', p)
            if mo:
                out.append(mo.group(1).strip())
                out.append(mo.group(2).strip())
                continue
            out.append(p)
    return out


def _extract_fields(text):
    answer, analysis, points = '', '', []
    if '【答案】' in text:
        after = text.split('【答案】', 1)[1]
        head = re.split(r'【(分析|详解|点睛|考点|解析|解答|点评)】', after, 1)[0]
        # 答案里的公式图不能剥：化学方程式、代数式常整条都是图，剥完就成空字符串。
        # 738609 第 46 题「(3)」「(4)」两小问全空就是这么来的。保留 【IMG:】，
        # 前端 render_q 会渲染成图；只有答案长度靠后面的截断兜住。
        answer = head
        # 首行本身就是完整的选择/判断答案时只取首行：解析版 PDF 的「【答案】B」后面
        # 常紧跟页码或公式碎片行（实测 head 抽出 'B\n1'），会污染答案并让 _ans_sane 拒收
        fl = answer.strip().split('\n')[0].strip()
        if (re.match(r'^[（(]?[A-DＡ-Ｄ]{1,4}[)）]?$', fl)
                or re.match(r'^[√×✓✗]$', fl)
                or re.match(r'^(?:正确|错误|对|错|是|否)$', fl)):
            answer = fl
        for m in re.finditer(r'【(分析|详解|点睛|考点|解析|点评)】(.*?)(?=【(?:分析|详解|点睛|考点|解析|点评|答案)】|$)', after, re.S):
            kind, body = m.group(1), m.group(2).strip()
            if kind == '考点':
                body = IMG_RE.sub(' ', body)
                points = [p.strip() for p in re.split(r'[，,；;、]', body) if 2 <= len(p.strip()) <= 22]
            else:
                analysis += ('\n' if analysis else '') + body
        return norm_space(answer), analysis.strip(), points
    # 没有【答案】标记：抓「答案：」「故答案为：」这类内嵌写法
    # 直接在原文上定位（图片占位符不影响「答案：」匹配），答案里的图保留不剥
    body = text
    marks = list(re.finditer(r'(?:故答案为|答案为|答案)\s*[：:]\s*', body))
    if marks:
        seg = body[marks[-1].end():]
        seg = re.split(r'(?:【(?:分析|详解|点睛|考点|解析|点评|解答)】|故答案为|答案为|答案\s*[：:])', seg, 1)[0]
        answer = norm_space(seg)
        if len(answer) > 400:
            answer = answer[:400]
        # 同 _extract_fields 开头那条：答案只有公式图时剥图会抽成空，回退保留图片标记
        if not answer:
            mi = re.search(r'(?:故答案为|答案为|答案)\s*[：:]\s*((?:\s*【IMG:[^】]+】\s*)+)', text)
            if mi:
                answer = mi.group(1).strip()
        ana = body[marks[-1].end():][len(answer):].strip()
        if ana:
            analysis = ana[:1500]
        return answer, analysis, points
    # 组卷网「解析版」：题干后直接跟【分析】【解答】【点评】，没有【答案】标记
    # 24aq：只取【解答】段会把【分析】的解题思路和【点评】的易错提示全丢掉，
    # 学生端只剩一句结论（全库 4,396 道解析仅剩【点评】或仅剩最后一句）。
    # 三段合并写进 analysis，answer 仍从【解答】段抽。
    if any(k in body for k in ('【解答】', '【分析】', '【详解】', '【解析】')):
        segs, main, solve = [], '', ''
        for m in re.finditer(
                r'【(分析|详解|解析|解答|点评|点睛)】(.*?)'
                r'(?=【(?:分析|详解|解析|解答|点评|点睛|考点|答案)】|$)', body, re.S):
            k, b = m.group(1), norm_space(m.group(2))
            if k == '解答':
                b = re.sub(r'^(?:解|解答|证明)\s*[：:]\s*', '', b)
                if not solve:
                    solve = b
            elif k in ('分析', '详解', '解析') and not main:
                main = b
            if b:
                segs.append(b)
        # 「故选：X」写在【解答】段里、【分析】段也非空时必须先看解答段，
        # 否则选择题答案整天抽不到（2024 深圳化学解析卷就栽在这）。
        # 解答段里没有「故选」时维持原逻辑（用【分析】段），避免打乱填空/解答题的答案抽取。
        seg = solve if (solve and re.search(r'故?选\s*[：:]?\s*[A-D]', solve)) else (main or solve)
        md = re.search(r'故?选\s*[：:]?\s*([A-DＡ-Ｄ])', seg)
        if md:
            answer = md.group(1)
        else:
            hits = list(re.finditer(r'[=＝]', seg))
            if hits:
                tail = seg[hits[-1].end():].strip(' 。．；;，,')
                if 0 < len(tail) <= 40 and not re.search(r'[，,。；;）)]', tail):
                    answer = tail
        if segs:
            analysis = '\n'.join(segs)[:1500]
    # 兜底：上面几条路径都没抽出答案，但原文案段其实就是一张公式图（化学方程式等），
    # 剥图必然抽成空。这时保留图，别让答案白丢。
    if not answer.strip():
        mi = re.search(r'(?:【(?:答案|解答)】|故答案为|答案为|答案\s*[：:])\s*'
                       r'((?:【IMG:[^】]+】\s*)+)', text)
        if mi:
            answer = mi.group(1).strip()
    return answer, analysis, points


def _split_options(text):
    if not re.search(r'[A-DＡ-Ｄ]\s*[.．、)）]', text):
        return []
    # 先砍掉粘在最后一个选项后面的大题标题、下一题、答案区
    cuts = [m.start() for m in OPT_TAIL.finditer(text)]
    body = text[:min(cuts)] if cuts else text
    labs = _label_spans(body)
    start = 0
    if not labs or labs[0][0] != 0:
        # 第一个标签不是 A（A 被图片吞掉、或整段没有标签）。
        # 例外 P1-OPT：题干与选项同处一段（「下列图形正确的是 【IMG】\nA．【IMG】\nB．…」），
        # 此时 A 在行首、前面是题干文字。只在「行首 A」这一种形态放宽，其余照旧不认。
        got = None
        for x in labs:
            if x[0] == 0 and (x[1] == 0 or body[x[1] - 1] in u'\n）)】：:．. \u3000'):
                got = x
                break
        if not got:
            return []
        start = got[1]
        pre_txt = body[:got[1]].strip()
        if len(pre_txt) < 5:
            return []
        labs = _label_spans(body[start:])
        if not labs or labs[0][0] != 0:
            return []
    tail = body[start:]
    segs = []
    for i, (li, s, e) in enumerate(labs):
        nxt = labs[i + 1][1] if i + 1 < len(labs) else len(tail)
        if any(x[0] == li for x in segs):
            continue  # 后面的 A/B/C 属于下一道题，丢掉
        segs.append((li, tail[e:nxt]))
    if [x[0] for x in segs] != list(range(len(segs))):
        return []
    cleaned = []
    for li, o in segs:
        o = IMG_RE.sub(lambda m: ' 【IMG:%s】 ' % m.group(1), o)
        o = re.sub(r'\s+', ' ', o).strip(' .．、;；:：')
        cleaned.append(o)
    cleaned = [c for c in cleaned if c]
    if len(cleaned) < 2:
        return []
    # 填空综合题里嵌的「（3）下列有关该反应的说法正确的是______（填字母序号）。A…B…C…」：
    # 选项之前题干已有两个以上小问，或最后一项后面又接（2）以后的小问 —— 都不是整题选项，
    # 整块留在题干里按填空题处理（化学/生物的多小问综合题高频）
    pre = body[:start + labs[0][1]]
    if len(re.findall(r'[（(]\s*[1-9]\s*[)）]', pre)) >= 2:
        return []
    if len(cleaned) <= 4 and re.search(r'[（(]\s*[2-9]\s*[)）]', cleaned[-1]):
        return []
    return cleaned[:8] if len(cleaned) >= 2 else []


def is_section_header(line):
    """判断是否题型小节标题"""
    if len(line) > 60:
        return None, None
    name = SEC_NAME_RE.search(line)
    if not name:
        return None, None
    prefixed = bool(SEC_PREFIX_RE.match(line))
    looks_header = ('分' in line or '题' in line) and ('（' in line or '(' in line or '：' in line or ':' in line)
    if not (prefixed or looks_header):
        return None, None
    if line.endswith('？') or line.endswith('?'):
        return None, None
    score = None
    mm = PER_SCORE_RE.search(line)
    if mm:
        score = float(mm.group(1))
    else:
        mt = SCORE_TOTAL_RE.search(line)
        if mt and int(mt.group(1)):
            score = round(float(mt.group(2)) / int(mt.group(1)), 2)
        else:
            mt2 = re.search(r'（\s*(\d+(?:\.\d+)?)\s*分\s*）', line)
            if mt2:
                nums = re.findall(r'\d+(?:\.\d+)?', line)
                # “（20分，每空1分）” 这类只给总分，无法推出单题分
                score = None
    return SECTION_TYPES.get(name.group(1), 'solve'), score


def detect_answer_start(lines):
    # 每题内嵌【答案】【详解】的解析版（组卷网/菁优网常见）：整卷没有独立答案区，
    # 由下面「卷末重排」分支的题号密度判据拦住（选项行被拆成伪题号时，题号密度虚高）。
    # 先做一次整体判断：绝大多数【答案】都跟在题干后面（不是以「12.【答案】」起行），
    # 说明答案逐题内嵌、全卷没有独立答案区，此时任何「卷末重排」猜测都会错配。
    n_inline = n_head = 0
    for ln in lines:
        if '【答案】' not in ln:
            continue
        m = NUM_LINE.match(ln)
        if m and m.group(2).strip().startswith('【答案】'):
            n_head += 1
        else:
            n_inline += 1
    if n_inline >= 8 and n_inline > n_head * 2:
        return None
    for i, ln in enumerate(lines):
        if ANS_HEAD.match(ln) and i >= 3 and i > len(lines) * 0.12:
            return i
    marks = []
    for i, ln in enumerate(lines):
        m = NUM_LINE.match(ln)
        if m and m.group(2).strip().startswith('【答案】'):
            marks.append((i, int(m.group(1))))
    if len(marks) >= 3:
        for i, num in marks:
            if num == 1:
                return i
        return marks[0][0]
    # “28.解析：…… 答案：……” 这种没有【答案】标记的答案区
    marks2 = []
    for i, ln in enumerate(lines):
        m = NUM_LINE.match(ln)
        if not m:
            continue
        rest = m.group(2).strip()
        if re.match(r'【?(?:解析|分析|详解|解答|点评|答案)】?', rest):
            nxt = ' '.join(lines[i:i + 4])
            if re.search(r'答案\s*[：:]|故答案为', nxt):
                marks2.append((i, int(m.group(1))))
    if len(marks2) >= 3 and marks2[0][0] > len(lines) * 0.25:
        return marks2[0][0]
    # 卷末「整卷重排一遍」答案区：前半试卷 1..N，后半又从 1 起、紧跟【答案】【分析】【详解】
    # 这类卷没有「参考答案」标题，只能靠编号回退识别（2025 各省中考解析版常见）
    first1 = None
    for i, ln in enumerate(lines):
        m = NUM_LINE.match(ln)
        if not m or int(m.group(1)) != 1:
            continue
        if first1 is None:
            first1 = i
            continue
        if i - first1 < 12:
            continue
        head_n = sum(1 for x in lines[:i] if NUM_LINE.match(x))
        tail = lines[i:]
        n_num = sum(1 for x in tail if NUM_LINE.match(x))
        n_ans = sum(1 for x in tail if '【答案】' in x or '答案：' in x)
        win = '\n'.join(lines[i:i + 12])
        if (head_n >= 8 and n_ans >= 3 and n_ans >= n_num * 0.5
                and re.search(r'【(?:答案|分析|详解|解答)】', win)):
            # 否决：候选点之后仍有成组选项行，说明这是「新一章的题目」而不是答案区
            # 2026《中考考前最后一课》化学解析版：3941 行「冲刺·终极预测练」题号回到 1、
            # 每题自带【答案】【详解】，被当成卷末答案区，前半 3940 行讲义全被当成题干
            n_opt = sum(1 for x in lines[i:i + 100] if OPT_LINE.match(x))
            if n_opt >= 4:
                continue
            return i
    # 卷末无「参考答案」标题的答案区（语文整卷最常见：答案直接以「15.…」「(三)16.…」接着排）
    # 判据：编号行在卷面后半段、每行都短、往后几乎没有选项行、编号大体递增
    cand = []
    first = {}
    for i, ln in enumerate(lines):
        m = ANS_NUM2.match(ln)
        if m:
            num = int(m.group(1))
            cand.append((i, num))
            first.setdefault(num, i)      # 这个编号第一次出现在第几行
    if len(cand) >= 6:
        for k, (i, num) in enumerate(cand):
            if i < len(lines) * 0.5:
                continue
            win = lines[i:i + 30]
            seq = [int(ANS_NUM2.match(x).group(1)) for x in win if ANS_NUM2.match(x)][:6]
            if len(seq) < 4:
                continue
            inc = sum(1 for a, b in zip(seq, seq[1:]) if b == a + 1)
            shorts = sum(1 for x in win if 2 <= len(x.strip()) <= 70)
            opts = sum(1 for x in win if OPT_LINE.match(x))
            if inc >= len(seq) - 2 and shorts >= len(win) * 0.45 and opts <= 2:
                if k > 0 and cand[k - 1][1] >= num:
                    continue
                win2 = lines[i:i + 60]
                # 答案区里常「先重述题目、再给答案」，所以看到题干特征不足以否定；
                # 只要成批出现「答案/解析/详解/点评」，就认它是答案区，直接采信。
                # 但 14613 实测：题目里出现「(答案合理即可)」这种字样，2 个字就把 2220 行
                # （真正的第 24 题）判成答案区，24~34 题连同卷末全部答案一起丢掉。
                # 所以「答案/解析字样」必须配「成批的短答案行」才算数。
                marks = sum(1 for x in win2 if ANS_MARK.search(x))
                ansrows = sum(len(SHORT_ANS.findall(x)) for x in win2)
                if marks >= 2 and ansrows >= 3:
                    return i
                # 否决（D202）：答案区一定「重述已做过的题号」，题号会回到 1、2 重新排；
                # 题干区的题号只会一路往上走，每个编号都是第一次出现。
                # 6192 学生版（20 题、整卷无答案）第 61 行是第 15 题，15 首次出现却被
                # 当成答案区起点，后半卷 15~20 题连着答案一起被吞掉——这是编造答案区。
                if first.get(num, i) == i:
                    continue
                # 再加一道：这段里「答案/解析」字样稀少、也没有成批短答案行，就不是答案区。
                # 18636 课时精讲：2477「2．图形旋转的性质：」、2936「4．点A(a－1，－4)…」
                # 都因题号重复被当答案区，后半 2383 行习题全丢。这两处 marks 只有 2，
                # 是正文里「(答案合理即可)」凑出来的；真答案区每题都带答案字样，marks 远大于 2。
                if marks < 4 and ansrows < 2:
                    continue
                return i
    return None


SER_TITLE_RE = re.compile(u'^\\s*(专题[一二三四五六七八九十0-9]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
SER_PREF_RE = re.compile(u'(专题[一二三四五六七八九十]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
SER_KEY_RE = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])(?![A-Za-z])')
SER_ONE_RE = re.compile(u'^(\\d{1,3})\\s*[.．、]\\s*([A-D])$')
SER_JUNK_RE = re.compile(u'见试题解答|见解析|略|解：|答：|无|\\-|—')


def series_pairs(lines):
    """合集卷切套：返回 [(题目段a, 题目段b, 答案段a, 答案段b)]；不是合集返回 []"""
    ts = [(i, re.sub(u'\\s+', u'', l)) for i, l in enumerate(lines) if SER_TITLE_RE.match(l)]
    if len(ts) < 6:
        return []
    pres = [SER_PREF_RE.match(k).group(1) if SER_PREF_RE.match(k) else k for _, k in ts]
    if pres[0] not in pres[1:]:
        return []
    split = next(j for j, p in enumerate(pres) if j > 0 and p == pres[0])
    if split < 3 or len(ts) - split < 3:
        return []
    qhead = [ts[x][0] for x in range(split)]
    qset, aset = {}, {}
    for i in range(split):
        qset.setdefault(pres[i], []).append(ts[i][0])
    for j in range(split, len(ts)):
        aset.setdefault(pres[j], []).append(ts[j][0])
    out = []
    for p, qa in qset.items():
        if p not in aset:
            continue
        a0 = qa[0]
        a1 = min([x for x in qhead if x > a0] + [ts[split][0]])
        b0 = aset[p][0]
        b1 = min([ts[j][0] for j in range(split, len(ts)) if ts[j][0] > b0] + [len(lines)])
        if a1 - a0 >= 8 and b1 - b0 >= 1:
            out.append((a0, a1, b0, b1))
    out.sort()
    return out


def _series_ans(seg):
    """答案段 -> {题号: 答案}"""
    ans, cur = {}, None
    for ln in seg:
        s = (ln or u'').strip()
        if not s:
            continue
        m1 = SER_ONE_RE.match(s)
        if m1:
            ans[int(m1.group(1))] = m1.group(2)
            cur = None
            continue
        ms = SER_KEY_RE.findall(s)
        if len(ms) >= 2:
            for a, b in ms:
                ans[int(a)] = b
            cur = None
            continue
        m = NUM_LINE.match(s)
        if m:
            cur = int(m.group(1))
            rest = m.group(2).strip()
            # 「2．D　解析：……」只取选项字母，解析不并进答案（R02 判据）
            mm = re.match(u'([A-D])[\\s\\u3000]*(?:解析|分析|详解|点评|答案)\\s*[：:，,]*', rest)
            if mm and len(rest) > 1:
                ans[cur] = mm.group(1)
                cur = None
            else:
                ans[cur] = rest
        elif cur is not None:
            ans[cur] = (ans[cur] + u' ' + s).strip()
    return ans


def series_parse(lines, pairs, unit_hint='', subject='', keep_num=False, trace=None):
    """逐套解析并合并：题目段照常解析，答案段按题号补答案"""
    out = []
    for (qa, qb, aa, ab) in pairs:
        qs = parse_lines(lines[qa:qb], unit_hint=unit_hint, subject=subject,
                         keep_num=keep_num, trace=trace, _no_series=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        ans = _series_ans(lines[aa:ab])
        for q in qs:
            a = (ans.get(q.get('seq')) or u'').strip()
            if not a or (SER_JUNK_RE.search(a) and len(a) <= 6):
                continue
            if not (q.get('answer') or u'').strip():
                q['answer'] = a
        out.extend(qs)
    return out


def _sec_index(line):
    m = SEC_PREFIX_RE.match(line)
    if not m:
        return None
    token = m.group(0).strip()
    mm = re.search(r'[一二三四五六七八九十]', token)
    if mm:
        return CN_NUM.get(mm.group(0))
    if 'Ⅰ' in token:
        return 1
    if 'Ⅱ' in token:
        return 2
    if 'Ⅲ' in token:
        return 3
    return None


def _mark_special_labels(lines):
    """把「例1．」「变式2-1．」「【例3】」改写成数字题号，交给统一流程处理

    「变式1-1」这类编号会在每个类型下重复出现，所以不按原文编号，
    而是按出现顺序统一编号（701、702、703…），保证不撞号且单调递增。
    """
    out = []
    counter = 700
    KEYWORDS = ('典例', '例题', '例', '变式', '拓展', '探究')
    for ln in lines:
        s = ln
        for kw in KEYWORDS:
            kw_re = kw + ('(?!如)' if kw == '例' else '')
            m = re.match(r'^\s*【?\s*' + kw_re + r'\s*(\d{1,2})(?:\s*[-－—]\s*(\d{1,2}))?\s*】?\s*[．.、:：]?\s*', s)
            if m and counter < 1000:
                counter += 1
                s = '%d．%s' % (counter, s[m.end():].strip())
                break
        out.append(s)
    return out


def _comma_numbering(lines):
    """老 .doc 里常见「1，题干」这种用逗号做编号的卷子。
    整篇统计一下，如果逗号编号明显占多数，就把「N，」改写成「N．」再走正常流程。
    """
    comma = sum(1 for l in lines if re.match(r'^\s*\d{1,2}\s*[，,]\s*(?![\d])', l))
    dot = sum(1 for l in lines if NUM_LINE.match(l))
    if comma < 3 or comma <= dot:
        return lines
    return [re.sub(r'^\s*(\d{1,2})\s*[，,]\s*', r'\1．', l, count=1) for l in lines]


def _score_numbering(lines):
    """「1（5分）下列……」这种题号后直接跟分值括号的写法（中考专项练习常见），
    补上分隔符，否则整份卷子切不出题。"""
    pat = re.compile(r'^\s*(\d{1,2})\s*[（(]\s*\d{1,2}\s*分\s*[)）]\s*')
    n = sum(1 for l in lines if pat.match(l))
    if n < 3:
        return lines
    return [pat.sub(lambda m: m.group(1) + '．', l, count=1) for l in lines]


def _di_numbering(lines):
    """「第1题．」「第12题.」这种编号（同步练习常见），改写成「1．」"""
    pat = re.compile(r'^\s*第\s*(\d{1,3})\s*题\s*[．.、:：]?\s*')
    n = sum(1 for l in lines if pat.match(l))
    if n < 3:
        return lines
    return [pat.sub(lambda m: m.group(1) + '．', l, count=1) for l in lines]


def _opt_run(ln):
    """这一行是不是选项行（A．… / B．… / 一行里塞了 A．B．C．D．）"""
    return len(re.findall(r'[AＡ][．.、]', ln)) >= 2 or re.match(r'^\s*[A-DＡ-Ｄ]\s*[．.、]', ln)


def _choice_auto_number(lines):
    """整份卷子一道编号都没有、但选择题成片（题干以（　）结尾、下面跟 A．B．C．D．），
    就按「选项块」反推题目边界，补上 1．2．3． 再走正常流程。
    只在「选择题」这一节里动手，其它节保持原样，避免切出垃圾题。"""
    if sum(1 for l in lines if NUM_LINE.match(l)) >= 3:
        return lines
    hdr = None
    for i, l in enumerate(lines):
        if re.match(r'^\s*[一二三四五六七八九十]+\s*[、.．]', l) and '选择' in l:
            hdr = i
            break
    if hdr is None:
        return lines
    end = len(lines)
    for j in range(hdr + 1, len(lines)):
        if re.match(r'^\s*[一二三四五六七八九十]+\s*[、.．]', lines[j]):
            end = j
            break
    # 选择题节里的选项块：[起, 止]
    blocks = []
    i = hdr + 1
    while i < end:
        if _opt_run(lines[i]):
            a = i
            while i + 1 < end and _opt_run(lines[i + 1]):
                i += 1
            blocks.append((a, i))
        i += 1
    if len(blocks) < 5:
        return lines
    starts = [hdr + 1] + [b[1] + 1 for b in blocks[:-1]]
    out = list(lines)
    no = 0
    for s, (a, _b) in zip(starts, blocks):
        if s > a or not out[s].strip():
            continue
        no += 1
        out[s] = '%d．%s' % (no, out[s].lstrip())
    return out


PREFIX_NUM = re.compile(r'^\s*(?:【\s*)?(?:真题|例题|例|变式|试题|考向|练习)\s*(\d{1,3})\s*(?:】)?\s*(?:[（(]|[.．、]\s*)?')


def _prefixed_numbering(lines, subject=''):
    """「真题1（2024·山东泰安·中考真题）…」这类题号：语文/英语专题卷整卷都是这个形态，
    NUM_LINE 一条也不认，整卷会被拆成 0 题或靠选项自动编号拼出假题。只在非数理学科启用。"""
    if subject not in ('语文', '英语', '历史', '道法', '生物', '地理', '科学'):
        return lines
    n = sum(1 for l in lines if PREFIX_NUM.match(l) and not NUM_LINE.match(l))
    if n < 3:
        return lines
    out = []
    for l in lines:
        m = PREFIX_NUM.match(l)
        if m and not NUM_LINE.match(l):
            out.append('%s．%s' % (m.group(1), l[m.end():].strip()))
        else:
            out.append(l)
    return out


def _noisy_prefix(lines):
    """「科_原创模拟预测题1．下列说法…」这种题号前面挂了一串来源标记的排版：
    把题号前面的杂字去掉，还原成「1．」。只在整个文件几乎没有标准编号时才动手。"""
    pat = re.compile(r'^([^\d]{1,14}?)(\d{1,2})\s*[.．、]\s*(?=[^\d])')
    if sum(1 for l in lines if NUM_LINE.match(l)) >= 3:
        return lines
    n = sum(1 for l in lines if pat.match(l))
    if n < 3:
        return lines
    out = []
    for l in lines:
        m = pat.match(l)
        if m and len(m.group(1).strip()) <= 12:
            out.append('%s．%s' % (m.group(2), l[m.end():].strip()))
        else:
            out.append(l)
    return out


def _meta_prefix_numbering(lines, subject=''):
    """组卷网化学卷：题干行以「（2020·单元测试·上海上海市）…」开头、题号被 Word 自动编号吞掉，
    NUM_LINE 一行不认，整卷 0 题。按这类来源前缀行出现顺序补回「1．2．3．」。"""
    if subject not in ('化学', '物理'):
        return lines
    pat = re.compile(r'^[\s]*[（(]\s*20\d{2}\s*[·•・]')
    hits = [i for i, l in enumerate(lines) if pat.match(l)]
    if len(hits) < 5:
        return lines
    # 正文里正常题号占比过高说明这卷本来就有编号，只是个别题干带来源前缀，不能整体重编
    num_total = sum(1 for l in lines if NUM_LINE.match(l))
    if len(hits) / float(len(hits) + num_total) < 0.45:
        return lines
    out, k = [], 0
    for l in lines:
        if pat.match(l):
            k += 1
            out.append('%d．%s' % (k, l.strip()))
        else:
            out.append(l)
    return out


def _paren_blank_numbering(lines, subject=''):
    """上海卷常见排版：题干末尾一个空的作答括号「(    )」，题号整体丢失（Word 自动编号被吞）。
    以「以空括号结尾、且不是选项行」的行作为题目起点，按顺序补题号。"""
    if subject not in ('化学', '物理', '数学', '生物'):
        return lines
    pat = re.compile(r'[（(][\s　]{2,}[）)]\s*$')
    starts = [i for i, l in enumerate(lines)
              if pat.search(l) and not re.match(r'^\s*[A-DＡ-Ｄ][．.、]', l) and len(l) < 400]
    if len(starts) < 5:
        return lines
    if sum(1 for l in lines if NUM_LINE.match(l)) >= 3:
        return lines
    out, k = [], 0
    for i, l in enumerate(lines):
        if i in set(starts):
            k += 1
            out.append('%d．%s' % (k, l.strip()))
        else:
            out.append(l)
    return out


EV_ANCHOR = re.compile(r'^\s*【\s*(例|例题|变式|真题)\s*(\d{1,3})(?:\s*[-－—]\s*(\d{1,3}))?\s*】\s*(.*)$')
EV_GROUP = re.compile(r'^\s*【\s*(题型|知识点|考点|方法|技巧|重难点|易错点|专题)\s*[^】]{0,40}】')


def _example_variant_numbering(lines):
    """「举一反三/专题N题型」讲义型文档（D201）：整篇用「【例1】…【变式1-1】…」分题，
    行首一个数字题号都没有，NUM_LINE 一条不认，整卷被切成 1~2 大块（题干里塞几千字讲解）。
    以【例N】/【变式N-M】为题目起点重排题号，【题型N】/【知识点N】整段（含讲解）丢弃。
    只在【例/变式】命中 >=3 且多于行首数字题号时启用，正常试卷不受影响。"""
    n_ev = sum(1 for l in lines if EV_ANCHOR.match(l))
    if n_ev < 3:
        return lines
    if n_ev <= sum(1 for l in lines if NUM_LINE.match(l)):
        return lines
    out, k, explain = [], 0, True
    for l in lines:
        if EV_GROUP.match(l):
            explain = True
            continue
        m = EV_ANCHOR.match(l)
        if m:
            explain = False
            k += 1
            out.append('%d．%s' % (k, m.group(4).strip()))
            continue
        if explain:
            continue
        out.append(l)
    return out


def _lone_num_line(l):
    """「1.」单独占一行的题号（行内没有题干文字）"""
    m = NUM_LINE.match(l)
    return bool(m) and not m.group(2).strip()


def reorder_lone_numbers(lines, look=6):
    """题号被 PDF 排到题干后面的卷（解析版 PDF 常见）：把「1.」这类孤立题号
    插回到本题题干之前，否则题干会被切进上一题、本题只剩选项。
    只在题号上方 6 行以内找，遇到空行/节标题/别的题号就停；
    结尾若是一串选项，只认以 A 开头的那一串（前面 D./C. 属于上一题，不动）。
    判据：整卷「题号夹在题干和 A．之间」的迹象要够多，否则本来正常的卷不动。"""
    lone = [i for i, l in enumerate(lines) if _lone_num_line(l)]
    nums = [l for l in lines if NUM_LINE.match(l)]
    if len(lone) < 3 or len(lone) < 0.6 * max(len(nums), 1):
        return lines      # 只有少数题号孤立 = 正常卷，别动
    stuck = 0
    for i in lone:
        prev = lines[i - 1] if i else ''
        nxt = lines[i + 1] if i + 1 < len(lines) else ''
        if (prev and not OPT_LINE.match(prev) and not NUM_LINE.match(prev)
                and re.match(r'^\s*[AＡ]\s*[.．、)）:：]', nxt or '')):
            stuck += 1
    if stuck < 2:
        return lines
    out = []
    moved = 0
    i = 0
    n = len(lines)
    while i < n:
        l = lines[i]
        if _lone_num_line(l) and out:
            j = len(out) - 1
            k = 0
            while j >= 0 and k < look:
                t = out[j]
                if not t.strip() or is_section_header(t)[0] or NUM_LINE.match(t):
                    break
                j -= 1
                k += 1
            seg_start = j + 1
            seg = out[seg_start:]
            a = len(seg)
            while a > 0 and OPT_LINE.match(seg[a - 1]):
                a -= 1
            pos = None
            if a < len(seg):
                # 结尾是一串选项：首行必须是 A，才认为这串属于本题
                if re.match(r'^\s*[AＡ]\s*[.．、)）:：]', seg[a]):
                    if a - 1 >= 0 and not OPT_LINE.match(seg[a - 1]):
                        pos = seg_start + a - 1      # 插到题干前
                # 首行不是 A（D./C. 打头）= 那是上一题的尾巴，不动
            else:
                # 上方整段都像题干：跳过开头的连续选项行（上一题尾巴），插到第一行正文前
                k2 = 0
                while k2 < len(seg) and OPT_LINE.match(seg[k2]):
                    k2 += 1
                if k2 < len(seg):
                    pos = seg_start + k2
            if pos is not None:
                out.insert(pos, l)
                moved += 1
                i += 1
                continue
        out.append(l)
        i += 1
    return out


QEDGE_SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
QEDGE_START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察|分解因式|因式分解|解方程)')
# §83.6：行首为汉字的小节标题，NUM_LINE 认不出来，会被上一题吃掉
SECT_HEAD = re.compile(u'^(题型\\s*[一二三四五六七八九十\\d]+|考点\\s*[一二三四五六七八九十\\d]+'
                       u'|能力提升练|基础过关练|当堂检测|课后作业|专项突破|巩固练习|拓展提升|拓展培优练'
                       u'|第\\s*\\d+\\s*(讲|课时|节)\\s*(?![\\(（])|知识点\\s*[一二三四五六七八九十\\d]+)')


def _sect_break(line):
    """小节标题整行（题型七…／能力提升练／考点九…）：丢掉这一行并断块，别并进上一题题干。
    只认「整行就是标题」：≤30 字、不以句号/问号/选项括号收尾、不含：，避免误伤正文里的同名短语。"""
    s = (line or '').strip()
    if not s or len(s) > 30:
        return False
    if not SECT_HEAD.match(s):
        return False
    if u'：' in s or u':' in s:
        return False
    if s[-1] in u'．。？?':
        return False
    if re.search(u'[，,。；;、]', s):   # 带逗号/顿号的是「知识点1形状 与大小不变， 相等…」这种正文行，不是标题
        return False
    return True


def _qedge_break(line, n2, num):
    """切块边界（D255）：这行是「完整新题开头」但题号与本卷序号明显不符（讲义全局编号
    或另起一组），就断开并丢弃后半段，避免把下一题吃进上一题题干。
    只认带出处括号或题面起始词、长度 >=18 的题号行，避免把知识点条目「1.导体：…」当边界。"""
    s = (line or '').strip()
    if not s or len(s) < 18 or len(s) > 90:
        return False
    # 只认两种「编号体系不对」：回退（小节重新从 1 起号）或全局编号（题号跳到几百）
    # 小幅向前跳（5→9 这类真跳号）不丢，免得连坐把后面整段吃掉
    if not (n2 < num or n2 - num >= 50):
        return False
    head = s.split(u'．', 1)[-1] if u'．' in s[:6] else s
    if u'：' in head[:6] or u':' in head[:6]:
        return False
    if QEDGE_SRC.search(s) or QEDGE_START.match(head.lstrip(u'.．、 ')):
        return True
    return False


def parse_lines(lines, unit_hint='', subject='', keep_num=False, trace=None, route=None, _no_series=False):
    # 试卷形态门（§76）：必须真有选项行（≥3 种字母）或填空线（≥5 且成密度）；
    # 知识点汇编（"1．过一点有且只有一条直线…"）两者都没有，过不了这道门
    def _looks_like_paper(ls):
        letters = set()
        for x in ls:
            if OPT_LINE.match(x):
                letters.add(x.strip()[0])
        if len(letters) >= 3:          # 真有 A/B/C/D 多选项
            return True
        blank = len(BLANK_RE.findall('\n'.join(ls)))
        return blank >= 8 and blank / max(len(ls), 1) > 0.05   # 填空型卷：填空线有密度

    # 答案区真伪（§76.7）：起点就是"参考答案/答案"标题、或首 10 行里"题号+短答案"成串，就是真答案区，
    # 不许关（rid=44283 参考答案、rid=15723 "11．成 12.900" 都是真答案；rid=48668 起点是题 6 题干，该关）
    def _ans_head_is_answer(ls, i):
        seg = [x.strip() for x in ls[i:i + 10] if x.strip()]
        if not seg:
            return True
        if ANS_ZONE.match(seg[0]):
            return True
        return sum(1 for x in seg if ANS_PAIR.match(x)) >= 3
    # 合集卷（专题训练/分册汇编）：一份文件里有多套「标题+题目段+答案段」，
    # 答案段标题与题目段同名。全局只能有一个答案区起点，detect 必然误判——
    # 14613《中考地理专题训练及答案》一份 20 套，答案区起点被判到第 24 题，
    # 24~34 题和卷末全部真实答案一起丢掉（2026-12-11 用户实测「答案完整」）。
    # 先按同名标题切套，逐套「题目段 + 对应答案段」解析，再合并。
    if not _no_series:
        _sp = series_pairs(lines)
        if _sp:
            return series_parse(lines, _sp, unit_hint=unit_hint, subject=subject,
                                keep_num=keep_num, trace=trace)
    # 学科网 2025 中考解析版用「【小问1详解】」分小问：先统一成【详解】，
    # 否则【答案】段没有结束标记，整段详解会被并进 answer
    lines = [SUBQ_NORM.sub(r'【\1】', x) if x else x for x in lines]
    lines = _mark_special_labels(clean_lines(lines))
    lines = _comma_numbering(lines)
    lines = _score_numbering(lines)
    lines = _di_numbering(lines)
    lines = _noisy_prefix(lines)
    lines = _example_variant_numbering(lines)
    lines = _prefixed_numbering(lines, subject)
    lines = _meta_prefix_numbering(lines, subject)
    lines = _paren_blank_numbering(lines, subject)
    lines = _choice_auto_number(lines)
    # 卷首说明（“1．考生须…”“2．本卷满分…”）会被当成题目，只在开头 40 行内、且带说明词时删
    keep = []
    for idx, l in enumerate(lines):
        m = NUM_LINE.match(l)
        flat = re.sub(r'\s', '', l)
        if (m and idx < 40 and len(flat) < 220
                and re.search(r'考生|答题卡|答题卷|考试时间|满分|分钟|试卷|不得(?:使用|在)|注意事项|准考证|作答|签字笔|铅笔|书写在', flat)):
            if trace:
                trace.drop(idx, l, '卷首说明')
            continue
        # 卷头元信息（「测试范围：1~4单元」「难度系数：0.66」）会被补题号逻辑当成第 1 题，整体错位
        if idx < 12 and re.match(r'^\s*(?:\d{1,2}\s*[．.、]\s*)?(?:测试范围|考试范围|难度系数|命题人|命题学校|审核人|满分|考试时间|用时)\s*[:：]', l):
            if trace:
                trace.drop(idx, l, '卷头元信息')
            continue
        keep.append(l)
    lines = keep
    if not lines:
        return []
    ans_start = detect_answer_start(lines)
    if trace:
        trace.ans_start(ans_start, len(lines))
    # §72 结构三分类路由：学生版（题区无答案、无答案区）关闭答案区识别，
    # 防止把页脚/下一题题号/装订线文字当成答案段吃进题干（§68 来源）。
    # 但知识点汇编（"1．过一点有且只有一条直线…"成条文）不是试卷，关掉答案区会切出上百条假题，
    # 必须有 PAPER_HINT 这道门：像试卷才路由（D14 实测 rid=18641 会 5→147）
    if (route and route.get('cls') == '学生版' and ans_start is not None
            and _looks_like_paper(lines) and not _ans_head_is_answer(lines, ans_start)):
        if trace:
            trace.ans_kind('学生版-答案区已关闭(@%s)' % ans_start)
        ans_start = None
    body = lines if ans_start is None else lines[:ans_start]
    ans_lines = [] if ans_start is None else lines[ans_start:]
    # 题号被 PDF 排到题干后面的卷（解析版 PDF）：只在题干区里归位，答案区不动
    body = reorder_lone_numbers(body)

    # ---------- 题干 ----------
    qs = []
    sec_type, sec_score = 'solve', None
    sec_no = 0
    sec_name = None
    expected = None
    last_num = 0
    i = 0
    while i < len(body):
        ln = body[i]
        st, sc = is_section_header(ln)
        if st:
            sec_type, sec_score = st, sc
            sec_no += 1
            sec_name = _sec_name(ln)
            expected = None
            i += 1
            continue
        m = NUM_LINE.match(ln)
        num = None
        if m:
            num = int(m.group(1))
        elif expected is not None:
            m2 = NUM_LOOSE.match(ln)
            if m2 and int(m2.group(1)) == expected:
                m = m2
                num = expected
        if m and num is not None:
            accept = False
            if expected is None:
                accept = True
            elif num == expected or expected < num <= expected + 2:
                accept = True
            elif num == 1 and qs:
                # 卷面「1．」重新起号：只有前面像「又一套卷」时才认，否则是材料题里的小问
                ctx = '\n'.join(body[max(0, i - 5):i])
                if last_num <= 3 or re.search(r'[（(][一二三四五六七八九十]{1,2}[）)]\s*$'
                                              r'|第\s*[一二三四五六七八九十]{1,2}\s*套|试卷\s*[一二三四五六七八九十]{1,2}\s*$', ctx):
                    accept = True
            elif num == last_num and num > 0:
                # 同一题号重复出现（排版错误），当作新题
                accept = len(qs) > 0 and num == last_num
            if accept:
                chunk = [m.group(2).strip()]
                if trace:
                    by = 'num' if NUM_LINE.match(ln) else 'loose-expected'
                    if num == 1 and qs:
                        by += '+restart'
                    if num == last_num and num > 0:
                        by += '+dup'
                    trace.q_begin(num, i, m.group(2), by)
                expected = num + 1
                last_num = num
                i += 1
                while i < len(body):
                    l2 = body[i]
                    m2 = NUM_LINE.match(l2)
                    n2 = int(m2.group(1)) if m2 else None
                    if n2 is None and expected is not None:
                        m2b = NUM_LOOSE.match(l2)
                        if m2b and int(m2b.group(1)) == expected:
                            n2 = expected
                    if n2 is not None and (n2 == expected or expected < n2 <= expected + 2 or n2 == num):
                        break
                    if n2 is not None and os.environ.get('PARSE_QEDGE', '1') != '0' and _qedge_break(l2, n2, num):
                        if trace:
                            trace.drop(i, l2[:60], '题号不符-断块丢弃')
                        break
                    if is_section_header(l2)[0]:
                        break
                    if os.environ.get('PARSE_SECT', '1') != '0' and _sect_break(l2):
                        if trace:
                            trace.drop(i, l2[:60], '小节标题-断块丢弃')
                        expected = None   # 新题组开始：下一行「1．」才认得出，否则会被 restart 判定挡掉
                        break
                    chunk.append(l2)
                    if '【答案】' in l2:
                        has_ans = True
                    i += 1
                q = _build_question(num, chunk, sec_type, sec_score, sec_no, sec_name)
                if q:
                    qs.append(q)
                    if trace:
                        trace.q_end(q['qtype'], len(q.get('options') or []),
                                    q.get('answer'), q.get('analysis'), len(chunk))
                continue
        i += 1

    # ---------- 答案 ----------
    if ans_lines:
        # 「1答案：C」「2答案：B」这类老教辅写法先规范化成「1．【答案】C」，
        # 否则下面的 has_block 判据（找 NUM_LINE / 【答案】）一条都命中不了，
        # 会误走 compact 分支、整卷 0 答案（rid=740522 实测）
        ans_lines = _spread_inline_nums(_norm_ans_head(ans_lines))
        # 组卷网「参考答案与试题解析」：每道题重排一遍，题干后跟【分析】【解答】
        # 【详解】【解析】必须算进来：菁优网/组卷网/学科网的解析版常用【详解】或【解析】，
        # 漏一个就让 loose 失效——答案区每个题号行都不被认成新题起点，整卷答案全归第一个块，
        # 27 题配 0 答案（#484635 用【详解】、#484236 用【答案】B【解析】）
        # 「解析 : 根据材料…」这种带空格的裸标签也必须算进来（深圳历史/道法答案版常见），
        # 否则【答案】单独占一行、题号行是「1. A」的卷判不出 loose，整卷 0 答案
        explain = sum(1 for ln in ans_lines
                      if '【解答】' in ln or '【分析】' in ln or '【详解】' in ln
                      or '【解析】' in ln
                      or re.search(r'【\s*\d{1,3}\s*题\s*(?:详解|解析|分析|解答|点睛)】', ln)
                      or re.match(r'\s*【?(?:解析|分析|详解|解答|点评)】?\s*[:：]', ln)) >= 3
        has_block = any('【答案】' in ln for ln in ans_lines) or any(
            (NUM_LINE.match(ln) or [None]) and re.match(r'【?(?:解析|分析|详解|解答|点评)】?',
                (NUM_LINE.match(ln).group(2).strip() if NUM_LINE.match(ln) else ''))
            for ln in ans_lines) or explain
        if has_block:
            if trace:
                trace.ans_kind('block-loose' if explain else 'block')
            _merge_block_answers(qs, ans_lines, loose=explain)
        else:
            if trace:
                trace.ans_kind('compact')
            _merge_compact_answers(qs, ans_lines)
        _merge_table_answers(qs, ans_lines)
        _merge_inline_key_answers(qs, ans_lines)

    out = []
    for k, q in enumerate(qs, 1):
        q['seq'] = k
        if not keep_num:
            q.pop('_num', None)
        q.pop('inline_answer', None)
        stem, ans, ana, tail = qclean.clean_question(q['stem'], q.get('answer') or '',
                                                     q.get('analysis') or '')
        q['stem'] = stem
        if ans or not q.get('answer'):
            q['answer'] = ans
        if ana:
            q['analysis'] = ana
        norm_a, can_grade = _finalize_answer(q['qtype'], q['answer'])
        if can_grade and norm_a:
            q['answer'] = norm_a
        q['has_answer'] = can_grade
        if not q['points']:
            q['points'] = knowledge.tag_question(q['stem'], unit_hint, subject, q['answer'])
        if PAGE_JUNK.search(q['stem']) and _junk_stem(q['stem']):
            if trace:
                trace.drop(-1, q['stem'], '答题卡页脚-丢弃')
            continue
        if len(q['stem']) < 4 and not q['options']:
            if trace:
                trace.drop(-1, q['stem'], '短题干无选项-丢弃')
            continue
        out.append(q)
    if trace:
        trace.end(len(out), sum(1 for q in out if q.get('has_answer')))
    return out


_SPREAD_NUM = re.compile(r'(?<![\d.])(\d{1,3})\s*[．.、]\s*(?=[^\s\d])')


def _spread_inline_nums(lines):
    """答案区「1．公共，反向延长线．  2．公共…  3．对顶角相等．」一行塞多题答案 → 拆成多行。
    老教辅答案册（如 rid=740844《相交线与平行线 同步试题及答案》127 题）全是这种排版，
    不拆的话整行只能配给第一个题号，其余 126 题永远抽不到答案、整卷被判无答案。"""
    out = []
    for ln in lines:
        ms = list(_SPREAD_NUM.finditer(ln))
        if len(ms) < 3:            # 只有 ≥3 个题号才当"答案串"拆；2 个可能是一条答案里引用了别的题号
            out.append(ln)
            continue
        head = ln[:ms[0].start()].strip()
        if head and len(head) > 12:          # 题号前有大段正文：这行不是答案串，别拆
            out.append(ln)
            continue
        if head:
            out.append(head)
        for a, b in zip(ms, ms[1:] + [None]):
            out.append(ln[a.start(): b.start() if b else len(ln)].strip().rstrip('，,'))
    return out


_ANS_PFX = re.compile(r'^\s*(\d{1,3})\s*(?:【?答案】?|【?解析】?|【?详解】?|【?解答】?|解)\s*[:：]\s*(.*)$')


def _norm_ans_head(lines):
    """「1答案：C　点拨：…」「2答案：B」「13解：设…」→ 「1．【答案】C　点拨：…」
    老教辅（.doc）答案区普遍是这种"题号紧贴答案"的写法，不改写的话 NUM_LINE 一条都匹配不上、
    整卷答案全丢（rid=740522 实测 14 题 0 答案）。"""
    out = []
    for ln in lines:
        m = _ANS_PFX.match(ln)
        out.append('%s．【答案】%s' % (m.group(1), m.group(2)) if m else ln)
    return out


def _merge_block_answers(qs, ans_lines, loose=False):
    """N.【答案】 逐题答案区；loose=True 时按「N．题干…【分析】【解答】」的解析卷格式切块"""
    by_key = {}
    by_name = {}
    cur, buf, cur_sec, cur_name = None, [], 1, None
    ans_lines = _spread_inline_nums(_norm_ans_head(ans_lines))
    for ln in ans_lines:
        plain = IMG_RE.sub(' ', ln).lstrip()
        si = _sec_index(plain)
        if si:
            cur_sec = si
            cur_name = _sec_name(plain)
        m = NUM_LINE.match(ln)
        if m and (loose
                  or m.group(2).strip().startswith('【答案】')
                  or re.match(r'【?(?:解析|分析|详解|解答|点评)】?', m.group(2).strip())
                  or (cur is not None and int(m.group(1)) == cur + 1)):
            if cur is not None:
                by_key[(cur_sec, cur)] = '\n'.join(buf)
                if cur_name:
                    by_name.setdefault((cur_name, cur), '\n'.join(buf))
            cur = int(m.group(1))
            buf = [ln]
        elif cur is not None:
            buf.append(ln)
    if cur is not None:
        by_key[(cur_sec, cur)] = '\n'.join(buf)
        if cur_name:
            by_name.setdefault((cur_name, cur), '\n'.join(buf))

    flat = {}
    for (s, n), txt in by_key.items():
        flat.setdefault(n, []).append(txt)
    be_names = {k[0] for k in by_name}
    # 答案区题号是全卷连号还是每节从 1 重排：同一个号落在两个节 → 重排
    _sn = {}
    for (s, n) in by_key:
        _sn.setdefault(n, set()).add(s)
    num_restart = any(len(v) > 1 for v in _sn.values())
    for q in qs:
        if q['answer']:
            continue
        txt = None
        qn = q.get('_sec_name')
        if by_name and _D406:
            # 答案区有板块标题：先同名/题型关键词匹配（D406）
            txt = _sec_lookup(by_name, q, q['_num'])
            if not txt and qn and (not _has_name(be_names, qn) or num_restart):
                # 板块名对不上，或答案区题号每节重排（同号必有多块）→ 同号不同块，宁缺毋滥
                continue
            if not txt:
                # 板块对上了、只是这一号在块里没有答案（解析版常见：某题解析跨页/编号错位）
                # 或题干板块名没解析出来，都退回序号
                txt = by_key.get((q['_sec'], q['_num']))
                if not txt:
                    cand = flat.get(q['_num'])
                    txt = cand[0] if cand and len(cand) == 1 else None
        else:
            # 老行为（PARSE_SECD406=0）：不看板块名，按序号，允许 flat 兜底
            txt = by_key.get((q['_sec'], q['_num']))
            if not txt:
                cand = flat.get(q['_num'])
                txt = cand[0] if cand and len(cand) == 1 else None
        if not txt:
            continue
        a, ana, pts = _extract_fields(txt)
        if a and _ans_sane(q, a):
            q['answer'] = a[:800]
            if ana:
                q['analysis'] = ana[:1500]
            continue
        # 抽不到规范答案：解答题就用整段解析兜底，客观题先试「故选B／答案：B」，再宁可留空
        if q['qtype'] in ('choice', 'multi'):
            m2 = re.search(r'故\s*选\s*([A-D])|应\s*选\s*([A-D])|答案\s*[:：]?\s*([A-D])(?![\u4e00-\u9fa5])', txt)
            if m2:
                val = next(g for g in m2.groups() if g)
                if _ans_sane(q, val):
                    q['answer'] = val
                    if ana:
                        q['analysis'] = ana[:1500]
                    continue
        if q['qtype'] == 'solve':
            q['answer'] = norm_space(re.sub(r'^\s*\d+\s*[.、．]\s*(?:【?(?:解析|分析|详解|解答)】?)?', '', txt))[:800]
        if ana:
            q['analysis'] = ana[:1500]
        if pts:
            q['points'] = pts


def _merge_inline_key_answers(qs, ans_lines):
    """「【答案】24．B 25．B 26．C」：一条答案行里塞多题答案的紧凑串（英语/语文解析版常见）"""
    key = {}
    for ln in ans_lines:
        if '【答案】' not in ln:
            continue
        body = ln.split('【答案】', 1)[1]
        for m in re.finditer(r'(\d{1,3})\s*[．.、]\s*([A-D]{1,4})(?=\s|$|\d{1,3}\s*[．.、])', body):
            key.setdefault(int(m.group(1)), []).append(m.group(2))
    if not key:
        return
    for q in qs:
        if q['answer'] or q.get('_num') not in key:
            continue
        cands = key[q['_num']]
        if len(cands) == 1 and _ans_sane(q, cands[0]):
            q['answer'] = cands[0]


def _merge_table_answers(qs, ans_lines):
    """题号 1 2 3 / 答案 D B C 这类散表答案（学科网深圳卷常见）"""
    pending = [q for q in qs if not q['answer']]
    if not pending:
        return
    table = {}
    i = 0
    while i + 1 < len(ans_lines):
        m = re.match(r'^\s*题\s*号\s*[：:]?\s*([0-9]+(?:\s+[0-9]+)*)\s*$', ans_lines[i])
        if m:
            nums = [int(n) for n in m.group(1).split()]
            nxt = ans_lines[i + 1]
            am = re.match(r'^\s*答\s*案\s*[：:]?\s*(.*)$', nxt)
            if am:
                toks = am.group(1).split()
                if len(toks) == len(nums):
                    for n, t in zip(nums, toks):
                        table.setdefault(n, t.strip('．.、,，;；'))
                    i += 2
                    continue
        i += 1
    for q in pending:
        v = table.get(q.get('_num'))
        if v:
            q['answer'] = v


def _finalize_answer(qtype, answer):
    """把答案规范成可判分的形式，返回 (answer, can_grade)"""
    a = (answer or '').strip()
    # 答案尾巴常粘上解析文字，截到标记前
    a = re.split(r'(?:易错提示|易错点|思路分析|名师详解|思路点拨|解题思路|考点|点睛|点评|分析)\s*[:：]', a)[0].strip()
    if not a:
        return '', 0
    tail = a
    for sep in ('答案：', '答案:', '答案'):
        if sep in a:
            tail = a.split(sep)[-1].strip(' ：:。.')
            break
    if qtype in ('choice', 'multi'):
        if len(tail) <= 14:
            letters = re.findall(r'[A-DＡ-Ｄ]', tail)
            if letters:
                return ''.join(l.upper().replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D')
                               for l in letters), 1
        return a, 0
    if qtype == 'judge':
        KEY = r'正确|错误|对|错|√|×|✗|✓'
        if len(tail) <= 12 and re.search(KEY, tail):
            return ('对' if re.search(r'正确|对|√|✓', tail) else '错'), 1
        if len(a) <= 20 and re.search(KEY, a):
            return ('对' if re.search(r'正确|对|√|✓', a) else '错'), 1
        return a, 0
    if qtype == 'fill':
        if len(tail) <= 30:
            return tail, 1
        if len(a) <= 30:
            return a, 1
        return a, 0
    # 解答题
    return a, 1 if len(a) >= 4 else 0


def _ans_sane(q, val, why=False):
    """答案形态与题型一致性门：形态明显是整卷答案表或来源标记的，宁可留空"""
    v = (val or '').strip()
    def no(r):
        return (False, r) if why else False
    def yes():
        return (True, '') if why else True
    if not v:
        return no('空')
    t = q['qtype']
    # 整卷答案表：A-D 连写 5 个以上，或 3 连写且整条答案很长（CCDDA CABCC BA）。
    # 多选题答案 ABC / BCD 只有 3–4 个字母，是合法答案，不能判表
    if re.search(r'[A-D]{5,}', v) or (re.search(r'[A-D]{3,}', v) and len(v) > 12):
        return no('整卷答案表')
    # √✓✗ 连出 3 个以上＝整卷判断表；「×」多半是乘号（(1)²×104N），不参与计数
    if len(re.findall(r'[√✓✗]', v)) >= 3:
        return no('整卷答案表')
    if re.search(r'\[?来源\s*[:：]|Zxx|xxk\.Com', v):
        return no('来源标记')
    t = q['qtype']
    # 判形态时用剥图后的文本：答案里带着公式图（"【IMG:xx】A"）不该影响选择/判断题的合法性，
    # 否则保留图片后长度超限、整卷答案被判不合法而全丢
    v2 = IMG_RE.sub(' ', v).strip() if '【IMG:' in v else v

    # D264v3：抽取层就拦脏值（D264 那 10 条补答案全是「答案区把题干重排」进来的）。
    # 这一门必须落在这里——放到回填那一步再判，脏值早随 q['answer'] 进了库，拦不到。
    s = re.sub(r'[\s\u3000\xa0]', '', IMG_RE.sub('', q['stem'] or ''))
    na = re.sub(r'[\s\u3000\xa0]', '', v2)
    if len(na) >= 6 and len(s) >= 6 and na[:12] == s[:12]:
        return no('题干回显')            # 答案与题干前 12 字逐字相同
    if re.match(r'^(计算|化简|解方程|解不等式|先化简|已知|如图|求|如果|若)', na):
        return no('解析正文开头')        # 「证明」不算：真答案常写「证明见解析」
    if t not in ('choice', 'multi', 'judge'):
        if len(na) == 1 and na in ('培', '思', '优', '勤', '学', '练', '金', '榜', '题', '库', '版', '权'):
            return no('页眉单字')        # 只认高频那几个；「动」「是」这类真题答案放行
        if len(re.findall(r'（[1-9ⅰ-ⅹ]）', na)) >= 2:   # 至少两个小问才判「空壳」，单个（1）升华 是正常答案
            rest = re.sub(r'（[1-9ⅰ-ⅹ]）[．.、]?', '', na)
            if not re.search(r'[0-9A-Za-z]', rest) \
                    and not re.search(r'见解析|图略|略', rest) \
                    and len(re.findall(r'[\u4e00-\u9fa5]', rest)) < 4 and len(rest) < 12:
                return no('小问空壳')    # （1） ．\n（2） ． ；含数字/字母/「见解析」的多空答案放行
        if re.search(r'(?:最大值|最小值|值为|等于|答案)\s*[，,]', na):
            return no('小问缺值')        # 最大值为 ，最小值为 思
        # 解析规则 §65.2 第 10–12 条：抽取层就拦，别等回填
        # 括号只数全角：数学里 [2,+∞)、[3,4) 的左右括号本来不对称，半角一律不判
        if na.count('（') != na.count('）'):
            return no('括号不闭合')
        # 以题号开头：只认「纯编号」或「编号+另一个编号」，不能把小数当题号
        # （2.85 / 1.4 h 是真题答案；2.85 会被 ^\d+\. 误判成题号，与 §17 的老坑同源）
        # 「5.2．」「18.84．」是小数答案带终止点，剥掉尾点后是纯小数 → 不是题号（D66 修）
        if re.match(r'^\d{1,3}\s*[．.、]\s*$', na):
            return no('以题号开头')
        _dec = na.strip(' ．.、\u3000')
        if not re.fullmatch(r'\d{1,3}[．.]\d{1,3}', _dec) \
                and re.match(r'^\d{1,3}\s*[．.、]\s*\d{1,3}\s*[．.、](?!\d)', na):
            return no('以题号开头')
        # answer 是最终值：超 60 字且带解题过程标记才判脏（多小问答案 60–120 字正常；
        # 语文/英语阅读的整段答案上千字也是真答案，不按长度一刀切——§26 的老教训）
        if len(na) > 60 and re.search(r'(?:解\s*[:：]|∵|∴|故选|答\s*[:：]|证明\s*[:：]|【分析】|【详解】|【解答】)', na):
            return no('超长含过程%d字' % len(na))

    if t in ('choice', 'multi'):
        letters = re.findall(r'[A-DＡ-Ｄ]', v2)
        if not letters:
            return no('选择无字母')
        if len(v2) > 20:
            return no('选择超20字')
        if len(letters) > 4:
            return no('字母超4个')
        return yes()
    if t == 'judge':
        if not re.search(r'正确|错误|对|错|√|×|✓|✗', v2):
            return no('判断无对错词')
        if len(v2) > 14:
            return no('判断超14字')
        return yes()
    return yes()


def _merge_compact_answers(qs, ans_lines):
    """参考答案： 一、1．3  1  2．前  上  /  二、1.B 2.C"""
    sec = 1
    sect = None
    entries = {}   # (sec, num) -> [value parts]
    ename = {}     # (板块标题, num) -> [value parts]
    for ln in ans_lines:
        probe = IMG_RE.sub(' ', ln).lstrip()   # 行首图片占位符会挡住「三、」这种小节标记
        si = _sec_index(probe)
        if si:
            sec = si
            sect = _sec_name(probe)
            ln = re.sub(r'^\s*[一二三四五六七八九十]+\s*[、.．]', '', probe)
        elif re.match(r'^\s*(选择题|单选题|判断题|填空题|计算题|解答题|应用题)', ln):
            sec += 1
            sect = _sec_name(ln)
            ln = re.sub(r'^\s*(' + SEC_WORDS + r')(（[^）]*）)?[：:，,]?\s*', '', ln)
        else:
            ln = re.sub(r'^\s*参考答案[：:]?\s*', '', ln)
        # 拆分 “1.xxx 2.yyy”（题号后紧跟数字的是小数，如 1.5÷，不能切）
        # 英语 PDF 答案常写成 “27.Whendo；28.Whydo；”，题号前只有「；」，没有空格
        parts = re.split(r'(?=(?:^|[\s；;，,、）)])\d{1,2}\s*[．.、](?!\d))', ln)
        for p in parts:
            m = re.match(r'^\s*(\d{1,2})\s*[．.、]\s*(?!\d)(.*)$', p.strip())
            if m:
                n, v = int(m.group(1)), m.group(2).strip()
                entries.setdefault((sec, n), []).append(v)
                if sect:
                    ename.setdefault((sect, n), []).append(v)
            elif entries:
                key = list(entries.keys())[-1]
                entries[key][-1] += ' ' + p.strip()

    def pick(val_parts):
        raw = ' '.join(val_parts).strip()
        val = re.sub(r'^[【(]?\s*答案[】)]?\s*[:：]?', '', raw).strip()
        # 不剥图：整条答案可能就是一张公式图，剥完就是空
        return val

    # 判断是否 sec 结构对得上：题干各小节的题号数
    sec_max = {}
    for q in qs:
        sec_max[q['_sec']] = max(sec_max.get(q['_sec'], 0), q['_num'])
    ans_sec_max = {}
    for (s, n) in entries:
        ans_sec_max[s] = max(ans_sec_max.get(s, 0), n)
    use_sec = len(ans_sec_max) > 1
    # 跨小节兜底：语文整卷题干按「一、二、三」分节、答案区却只有「1.2.3.」连续编号，
    # 只有按题号全局唯一命中时才认，避免两套卷串答案
    flat = {}
    for (s, n), v in entries.items():
        flat.setdefault(n, []).append(v)
    # 正文小节在答案区里缺号（如答案区只从「三、」起）：缺号那几节不配，其余小节照配
    body_secs = {q['_sec'] for q in qs}
    lost_secs = body_secs - set(ans_sec_max) if use_sec else set()
    be_secs = {k[0] for k in ename}
    # 答案区题号是「每节从 1 重排」还是「全卷连号」：同一个号出现在两个节里 → 重排
    seen_num = {}
    for (s, n) in entries:
        seen_num.setdefault(n, set()).add(s)
    num_restart = any(len(v) > 1 for v in seen_num.values())
    for q in qs:
        if q['answer']:
            continue
        val = None
        qn = q.get('_sec_name')
        if _D406 and be_secs:
            v = _sec_lookup(ename, q, q['_num'])
            if not v and qn and (not _has_name(be_secs, qn) or num_restart):
                # 板块名对不上，或答案区题号每节重排（同号必有多块）→ 同号不同块，宁缺毋滥
                # 43133 实证：题干「三、解决问题」第 4 题拿到「二、仔细判一判」的 √
                continue
            if not v:
                # 板块对上了但块内缺这一号（解析版编号错位），或题干板块名没出来 → 退回序号
                v = entries.get((q['_sec'], q['_num']))
            if not v:
                continue
            val = pick(v)
            if val and _ans_sane(q, val):
                q['answer'] = val[:400]
            continue
        # 答案区是扁平列表（没有板块标题）时才退回按序号，这时不存在跨板块串号问题
        if use_sec and q['_sec'] in lost_secs:
            continue
        if use_sec:
            v = entries.get((q['_sec'], q['_num']))
            if v:
                val = pick(v)
        if not val:
            v = entries.get((q['_sec'], q['_num']))
            if v:
                val = pick(v)
        if not val and not use_sec:
            v = entries.get((1, q['_num']))
            if v:
                val = pick(v)
        if not val:
            cands = flat.get(q['_num']) or []
            if len(cands) == 1:
                val = pick(cands[0])
        if val and _ans_sane(q, val):
            q['answer'] = val[:400]


PAGE_JUNK = re.compile(r'请?在各?题(目)?的?答题区(域)?内?作答|超出黑色矩形|答案无效|密封线|装订线|此卷只装订|缺考标记|条形码粘贴处')
_JUMP_RE = re.compile(r'[\s，。；：、（）()【】]')


def _junk_stem(st):
    """题干是否由答题卡说明/页脚重复拼成：去掉含说明的行后剩余不足 20 字"""
    rows = [x for x in st.split('\n') if x.strip()]
    keep = [x for x in rows if not PAGE_JUNK.search(x)]
    rest = _JUMP_RE.sub('', ''.join(keep))
    return len(rest) < 20 and len(_JUMP_RE.sub('', ''.join(rows))) > 24


INL_ANS = re.compile(u'[（(]\\s*([A-DＡ-Ｄ])\\s*[）)]')
_AN_CH = {u'Ａ': u'A', u'Ｂ': u'B', u'Ｃ': u'C', u'Ｄ': u'D'}


def _inline_choice_ans(stem):
    u"""题干把答案印在括号里（「…的结果是( B  )」）：抽出来，括号清空。
    只在「唯一一个括号字母 + 位于题干尾部」时认，避免把「（A）」这种选项引用当答案。
    """
    if not stem:
        return None, stem
    ms = list(INL_ANS.finditer(stem))
    if len(ms) != 1:
        return None, stem
    m = ms[0]
    if m.start() < 4 or len(stem) - m.end() > 10:
        return None, stem
    ch = _AN_CH.get(m.group(1), m.group(1))
    return ch, (stem[:m.start()] + u'（　）' + stem[m.end():]).strip()


def _sec_name(line):
    """板块标题归一化：去掉图占位符、序号、空白、标点、分值括注，只留前 8 个有效字。
    「二、仔细判一判（每题1分，共5分）」→「仔细判一判」
    题干板块和答案板块的标题用这个串配对，避免只靠序号（序号两边常常对不上）。"""
    s = IMG_RE.sub(' ', line or '')
    s = SEC_PREFIX_RE.sub('', s)
    s = re.sub(r'[（(][^）)]*(?:分|题)[^）)]*[）)]', '', s)
    s = re.sub(r'[\s　、，。：:；；．.·\-—_]+', '', s)
    s = s[:8]
    # 含数字/百分号/括号的“板块名”基本是把题干第一行误当标题（如「2286%读作(」），不能拿去配
    if re.search(r'[0-9０-９%％()（）]', s):
        return None
    return s if len(s) >= 2 else None


def _name_eq(a, b):
    """板块名是否指同一块：相等、互相包含（「判断题」⊂「小升初复习判断题」）都算"""
    if not a or not b:
        return False
    if a == b or a in b or b in a:
        return True
    ta, tb = a[-4:], b[-4:]
    return len(ta) >= 3 and len(tb) >= 3 and (ta in tb or tb in ta)


def _has_name(names, qn):
    """答案区是否存在与题干同名的板块（用于区分「同号不同块」与「块内缺这一号」）"""
    if not qn:
        return False
    return any(_name_eq(qn, nm) for nm in names if nm)


SEC_KW = {'judge': ('判断',), 'choice': ('选择', '单选'), 'multi': ('多选', '选择'),
          'fill': ('填空',), 'solve': ('计算', '解答', '应用', '解决', '作图', '操作', '综合')}


def _sec_lookup(mapping, q, num):
    """取同号答案块：先同名精确，再按名字包含关系，最后按题型关键词（D406）
    题型兜底解决「题干那块叫『第六单元认识图形』、答案那块叫『判断题』」的卷。"""
    qn = q.get('_sec_name')
    v = mapping.get((qn, num)) if qn else None
    if v:
        return v
    for (nm, n), vv in mapping.items():
        if n != num:
            continue
        if qn and _name_eq(qn, nm):
            return vv
        for kw in SEC_KW.get(q.get('qtype') or '', ()):
            if kw in nm:
                return vv
    return None


def _build_question(num, chunk, section_type, section_score, sec_no, sec_name=None):
    text = '\n'.join(chunk).strip()
    if not text:
        return None
    stem_text = text.split('【答案】')[0] if '【答案】' in text else text
    options = _split_options(stem_text)
    if options:
        stem = ''
        for ln in chunk:
            spans = _label_spans(ln)
            mo = spans[0] if spans else None
            if mo or '【答案】' in ln:
                if mo:
                    stem += ' ' + ln[:mo[1]]
                break
            stem += ' ' + ln
        stem = stem.strip() or stem_text.strip()
    else:
        stem = stem_text

    if options and len(options) >= 2:
        qtype = 'multi' if section_type == 'multi' else 'choice'
    elif section_type == 'judge':
        qtype = 'judge'
    elif section_type == 'fill':
        qtype = 'fill'
    elif BLANK_RE.search(stem) and len(stem) < 160:
        qtype = 'fill'
    else:
        qtype = 'solve'

    answer, analysis, points = _extract_fields(text)
    if not answer:
        ia, new_stem = _inline_choice_ans(stem)
        if ia:
            answer = ia
            stem = new_stem
    if qtype in ('choice', 'multi') and len(options) < 2:
        return None

    score = section_score or DEFAULT_SCORE.get(qtype, 2.0)
    m = re.search(r'[（(]\s*(?:本题|每题|共)?\s*(\d+(?:\.\d+)?)\s*分\s*[)）]', text)
    if m:
        try:
            score = float(m.group(1))
        except Exception:
            pass

    stem = norm_space(stem)
    stem = re.sub(r'^[（(]\s*\d+(?:\.\d+)?\s*分\s*[)）]\s*', '', stem)
    imgs = IMG_RE.findall(text)
    return {
        '_num': num,
        '_sec': sec_no,
        'qtype': qtype,
        'stem': stem,
        'options': options,
        'answer': answer,
        'analysis': analysis,
        'points': points,
        'score': min(max(score, 0.5), 30.0),
        'images': list(dict.fromkeys(imgs)),
        'inline_answer': bool(answer),
        '_sec_name': sec_name,
    }


def _bind_orphan_figs(qs):
    """题干写了「如图」却没有图的题：把邻题末尾那张没人引用的图挪过来（一张图只挂一次）"""
    FIGW = re.compile(r'如图|图中|下图|上图|见图|图象|图像')
    TAG = re.compile(r'【(?:IMG|FIG):[^】]+】')
    moved = 0
    for i, q in enumerate(qs):
        s = q.get('stem') or ''
        if not re.search(r'如图|图中|下图|上图|见图', s) or TAG.search(s):
            continue
        for j in (i - 1, i + 1):
            if not (0 <= j < len(qs)):
                continue
            other = qs[j]
            o = other.get('stem') or ''
            tags = TAG.findall(o)
            if tags and not FIGW.search(o):
                fn = tags[-1]
                other['stem'] = o.replace(fn, '', 1).strip()
                q['stem'] = (s + ' ' + fn).strip()
                moved += 1
                break
    return moved


def _broken_stem(s):
    s = (s or '').strip()
    if len(re.sub(r'\s', '', s)) <= 2:
        return '空题干'
    ls = [x.strip() for x in s.split('\n') if x.strip()]
    if len(ls) >= 6:
        short = sum(1 for x in ls if len(x) <= 2)
        if short / float(len(ls)) >= 0.4:
            return '打散'
    return None


def _stem_preview(text, n=120):
    t = re.sub(r'\s+', '', text or '')
    t = re.sub(r'[\\/|]{2,}', '', t).strip('　 ．,，、；;：:')
    if len(t) <= n:
        return t
    return t[:n].rstrip('＝=+＋-−×÷（(、，,') + '……'


def _pdf_blocks(doc):
    """卷面题块（题号 → 页号 + 裁切框），遇【答案】【解析】截止，避开压进答案行的大图"""
    import map_paper as mp
    blocks = {}
    for pno in range(doc.page_count):
        pg = doc[pno]
        lines = mp.page_lines(pg)
        marks = []
        for i, (y0, y1, t, x0, x1) in enumerate(lines):
            if not t:
                continue
            m = mp.MARK.match(t)
            if m and float(y1) < pg.rect.height - 40:
                marks.append((i, int(m.group(1)), y0))
            elif marks and re.match(r'^【\s*(答案|解析|分析|详解|点睛|点评|考点|专题)', t):
                marks.append((i, None, y0))
        for k, (i, n, y0) in enumerate(marks):
            if n is None or n in blocks:
                continue
            end_i = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
            y_end = marks[k + 1][2] if k + 1 < len(marks) else pg.rect.height - 46
            for j in range(i + 1, end_i):
                if lines[j][2] and mp.OPTA.match(lines[j][2]):
                    y_end = min(y_end, lines[j][0] - 2)
                    break
            body = [z for z in lines[i:end_i] if z[0] < y_end - 1]
            if not body:
                continue
            blocks[n] = {'pno': pno, 'y0': y0,
                         'y1': min(max(z[1] for z in body) + 6, y_end),
                         'x0': max(18, min(z[3] for z in body) - 6),
                         'x1': min(pg.rect.width - 14, max(z[4] for z in body) + 6),
                         'text': ''.join(z[2] for z in body)}
    for pno in range(doc.page_count):
        pg = doc[pno]
        lines = mp.page_lines(pg)
        ys = [y0 for (y0, y1, t, x0, x1) in lines
              if t and re.match(r'^【\s*(答案|解析|分析|详解|点睛|点评)', t)]
        if not ys:
            continue
        imgs = [(y0, y1) for (y0, y1, t, x0, x1) in lines if not t]
        for n, b in blocks.items():
            if b['pno'] != pno:
                continue
            for y in ys:
                if not (b['y0'] < y < b['y1'] + 4):
                    continue
                cut = y - 4
                for iy0, iy1 in imgs:
                    if iy0 < y <= iy1 + 2 and iy0 > b['y0'] + 6:
                        cut = min(cut, iy0 - 3)
                b['y1'] = min(b['y1'], cut)
    return blocks


def _fill_missing_figs(path, qs, media_dir, prefix='q'):
    """题干写了「如图」却没有图：从该题题块里把文字下方的图形区裁成【FIG:】补上"""
    import pymupdf
    import map_paper as mp
    need = [q for q in qs if re.search(r'如图|图中|下图|上图|见图', q.get('stem') or '')
            and not re.search(r'【(?:IMG|FIG):', q.get('stem') or '')]
    if not need:
        return 0
    os.makedirs(media_dir, exist_ok=True)
    doc = pymupdf.open(path)
    try:
        blocks = _pdf_blocks(doc)
        if not blocks or abs(len(blocks) - len(qs)) > 2:
            return 0
        hit = 0
        for q in need:
            b = blocks.get(q.get('seq'))
            if not b:
                continue
            pg = doc[b['pno']]
            lines = mp.page_lines(pg)
            ys = [y1 for (y0, y1, t, x0, x1) in lines if t and b['y0'] <= y0 <= b['y1']]
            y_top = (max(ys) if ys else b['y0']) + 3
            y_bot = min(b['y1'] + 2, pg.rect.height - 6)
            if y_bot - y_top < 24:
                continue
            fn = 'fig_%s_%d.png' % (prefix, q['seq'])
            out = os.path.join(media_dir, fn)
            if not os.path.exists(out):
                pg.get_pixmap(clip=pymupdf.Rect(b['x0'], y_top, b['x1'], y_bot), dpi=300).save(out)
            q['stem'] = (q['stem'] + ' 【FIG:%s】' % fn).strip()
            if fn not in q['images']:
                q['images'].append(fn)
            hit += 1
        return hit
    finally:
        doc.close()


def rescue_pdf_stems(path, qs, media_dir, prefix='q'):
    """打散/空题干统一抢救：按卷面题号裁整题块图，题干改成「汉字摘要 + 【FIG:】」"""
    import pymupdf
    bad = [q for q in qs if _broken_stem(q.get('stem'))]
    if not bad:
        return 0
    os.makedirs(media_dir, exist_ok=True)
    doc = pymupdf.open(path)
    try:
        blocks = _pdf_blocks(doc)
        if not blocks or abs(len(blocks) - len(qs)) > 2:
            return 0
        hit = 0
        for q in bad:
            b = blocks.get(q.get('seq'))
            if not b:
                continue
            h = doc[b['pno']].rect.height - 6
            rect = pymupdf.Rect(b['x0'], max(6, b['y0'] - 2), b['x1'], min(b['y1'], h))
            if rect.height < 14 or rect.width < 60:
                continue
            fn = 'stem_%s_%d.png' % (prefix, q['seq'])
            out = os.path.join(media_dir, fn)
            if not os.path.exists(out):
                doc[b['pno']].get_pixmap(clip=rect, dpi=300).save(out)
            q['stem'] = (_stem_preview(b.get('text')) + ' 【FIG:%s】' % fn).strip()
            if fn not in q['images']:
                q['images'].append(fn)
            hit += 1
        return hit
    finally:
        doc.close()


_SRC_TAG = re.compile(r'^[（(][^（()）]{0,60}(?:20\d{2}|19\d{2}|·|期末|期中|月考|真题|模拟|专题|单元)[^）)]{0,40}[）)]\s*')


def _strip_src_tag(s):
    """剥掉题干开头的来源标注「（25-26八年级上·全国·单元测试）」
    —— 教师版专题卷几乎每题都带同一串标注，不剥会让前 40 字全部撞车、把整卷题合并成个位数"""
    out = _SRC_TAG.sub('', s or '')
    return out or (s or '')


def _merge_paper_dup(qs):
    """卷内同题合并（D262.2）：同一卷里「题干归一化后前 40 字完全相同」的题只留一条。
    「原卷 + 解析版放同一个文件」的资料会把同一批题切两遍，不合并就入库会让题数翻倍、
    重复题进池（732806 54 题 vs 库里 27 题就是这么来的）。保留卷面靠前的一条，
    把后面那条的答案/解析/选项/图搬过来。返回 (qs, 删掉条数)。

    D15 修订：判重键先剥来源标注，并要求两条题干长度相差 ≤25%，否则不合并 ——
    rid=739068《平行线拐点模型（教师版）》37 题合并掉 47 条、全卷变 noanswer 就是这么撞出来的。"""
    def _n(s):
        s = re.sub(r'【(?:IMG|FIG):[^】]+】', '', s or '')   # 图标记不参与判重（原卷版/解析版图名不同）
        s = re.sub(r'\s+', '', s)
        return re.sub(r'[\u3000\xa0]', '', _strip_src_tag(s))

    g = {}
    for i, q in enumerate(qs):
        k = _n(q.get('stem'))[:40]
        if len(k) >= 16:
            g.setdefault(k, []).append(i)
    drop = set()
    for _k, idx in g.items():
        if len(idx) < 2:
            continue
        keep = idx[0]
        for j in idx[1:]:
            a, b = qs[keep], qs[j]
            la, lb = len(_n(a.get('stem'))), len(_n(b.get('stem')))
            if min(la, lb) / max(la, lb, 1) < 0.75:      # 长短差太多不是同题，是同前缀的两道题
                continue
            for f in ('answer', 'analysis'):
                if not (a.get(f) or '').strip() and (b.get(f) or '').strip():
                    a[f] = b[f]
            if b.get('has_answer') and not a.get('has_answer'):
                a['has_answer'] = True
            if not a.get('options') and b.get('options'):
                a['options'] = b['options']
            for fn in (b.get('images') or []):
                if fn not in a.setdefault('images', []):
                    a['images'].append(fn)
            drop.add(j)
    return [q for i, q in enumerate(qs) if i not in drop], len(drop)


def parse_resource(resource):
    """解析单份资料，返回 (status, questions, msg)"""
    rid = resource['id']
    path = resource['path']
    media_dir = os.path.join(MEDIA_DIR, str(rid))
    os.makedirs(media_dir, exist_ok=True)
    trace = None
    try:
        import parselog
        if parselog.enabled():
            trace = parselog.Trace(rid, resource.get('name') or '', path)
    except Exception:
        trace = None
    try:
        subj = (resource.get('subject') or '')
        subsup = ('化学' in subj or '科学' in subj or '物理' in subj)
        # R01：数学走「几何重建」（rich）通道，但默认关闭——见 解析器能力评估_D19。
        # 实测：简单分数/上标能修（5/3、x²、a³），复合公式（分子带指数、括号、负号）仍会错位，
        # 对 1,827 卷全量启用会引入新错。需要时用 PARSE_SUBSUP_MATH=1 打开做定向试验。
        rich = ('数学' in subj) and os.environ.get('PARSE_SUBSUP_MATH', '0') != '0'
        lines, images = textkit.extract_text_lines(path, media_dir, 'p%d' % rid, subsup=subsup, rich=rich,
                                                   xaware=(os.environ.get('PARSE_XAWARE', '0') != '0' and ('数学' in subj or subj == '')),
                                                   absorb=('数学' in subj) and os.environ.get('PARSE_ABSORB', '1') != '0')
        textkit.convert_wmf_to_png(media_dir)
    except Exception as e:
        return 'failed', [], '抽取失败: %s' % e, 0
    # §72 结构三分类路由：默认开启（PARSE_ROUTE=0 可关闭走旧逻辑）
    route = None
    if os.environ.get('PARSE_ROUTE', '1') != '0':
        try:
            import paper_class
            route = paper_class.classify('\n'.join(lines))
        except Exception:
            route = None
    text_len = sum(len(x) for x in lines)
    if text_len < 150:
        return 'scanned', [], '文本过少（可能是扫描版/图片版 PDF）', 0
    # 讲义型（【例N】/【变式N-M】锚点）的题号化交给 parse_lines 内部做（在 clean_lines 之后）。
    # 曾在这里提前调用一次，结果是「clean 前编号 + clean 后再编号」两次，题块被拆坏：
    # rid=739465 直接走 parse_lines 得 79 题 11 答案，提前编号后只剩 69 题 1 答案（D16-P0 定位）
    qs = try_multi_set(lines, subject=resource.get('subject') or '', unit_hint=resource.get('unit') or '')
    if qs is not None:
        print('[mset] 卷%d 按多套卷切分 %d 题 %d 答' % (rid, len(qs), sum(1 for q in qs if q.get('answer'))))
    if qs is None:
        qs = parse_lines(lines, unit_hint=resource.get('unit') or '', subject=resource.get('subject') or '',
                         keep_num=True, trace=trace, route=route)
    # 去掉卷首说明（注意事项/答题卡说明）被误当成题目的段落
    INSTR = re.compile(r'^(注意事项|答题前|本试卷|考生务必|选择题答案|请将答案|请用2B|答题卡|考试时间|满分)')
    qs = [q for q in qs if not INSTR.match((q.get('stem') or '').strip())]
    for i, q in enumerate(qs, 1):
        q['seq'] = i
    # 选项被切碎（综合题压成选择题）：解析时就拼回正文，别等事后扫库
    try:
        import unsplit_fix, ans_split
        for q in qs:
            unsplit_fix.apply(q)
            ans_split.apply(q)
    except Exception as e:
        print('选项/答案后处理跳过:', e)
    if len(qs) < 3:
        return 'failed', qs, '只解析出 %d 道题' % len(qs), 0
    try:
        ext = (resource['ext'] or '').lower()
    except Exception:
        ext = ''
    # 题干打散/空题干：按卷面题号裁整题块图，题干留摘要 + 【FIG:】（PDF 公式碎片顽疾的统一处理）
    if ext == '.pdf':
        try:
            n_fix = rescue_pdf_stems(path, qs, media_dir, 'q%d' % rid)
            if n_fix:
                print('题干打散裁图 %d 题' % n_fix)
        except Exception as e:
            print('题干打散裁图跳过:', e)
    try:
        _bind_orphan_figs(qs)
    except Exception as e:
        print('无图题补图跳过:', e)
    try:
        if ext == '.pdf':
            _fill_missing_figs(path, qs, media_dir, 'q%d' % rid)
    except Exception as e:
        print('缺图裁切跳过:', e)
    # 仍是空题干又没图的，直接丢（卷里没有对应的可见题面）
    qs = [q for q in qs if not (_broken_stem(q.get('stem')) == '空题干'
                                and not re.search(r'【(?:IMG|FIG):', q.get('stem') or ''))]
    # 卷内同题合并（D262.2）：不合并就去入库，会让「原卷+解析版同文件」的卷题数翻倍
    _d262_dup = 0
    try:
        qs, _d262_dup = _merge_paper_dup(qs)
        if _d262_dup:
            print('[dedup] 卷%d 卷内同题合并 %d 条' % (rid, _d262_dup))
    except Exception as _e2:
        print('[dedup] 卷%d 卷内合并跳过：%s' % (rid, _e2))
    for k, q in enumerate(qs, 1):
        q['seq'] = k
    for q in qs:
        for fn in IMG_RE.findall(q.get('stem') or ''):
            if fn not in q['images']:
                q['images'].append(fn)
        fixed = []
        for fn in q['images']:
            alt = os.path.splitext(fn)[0] + '.png'
            if fn.lower().endswith(('.wmf', '.emf')):
                if os.path.exists(os.path.join(media_dir, alt)):
                    fn = alt
                else:
                    continue
            if os.path.exists(os.path.join(media_dir, fn)):
                fixed.append(fn)
        q['images'] = fixed
    # D413：答案里的公式图引用统一改成已转好的 png。
    # 库里答案出现 18,318 题引用 .wmf/.emf（前端不认，答案显示成空白或只剩标点，
    # 老师看到的就是「答案错了」）。textkit 已把 wmf 转成同名 png，这里只做引用替换。
    def _png_ref(m):
        fn = m.group(1)
        if fn.lower().endswith(('.wmf', '.emf')):
            alt = os.path.splitext(fn)[0] + '.png'
            if os.path.exists(os.path.join(media_dir, alt)):
                return '【IMG:%s】' % alt
        return m.group(0)
    for q in qs:
        a = q.get('answer') or ''
        if '.wmf' in a.lower() or '.emf' in a.lower():
            q['answer'] = IMG_RE.sub(_png_ref, a)
    # 原卷对照（D247）：把抽出来的题干回原卷题号块核对，覆盖率低的题打 _cov 标记。
    # 讲义、答案汇编、无题号资料切不出题块时 verdict=noblocks，一律不判——宁放过不误杀。
    # 这一步就是老师「解析完必须跟原卷查差异」那条口径，此前只存在于文字规则里。
    orig_extra = ''
    orig_verdict = None
    try:
        import origcheck as _oc
        if resource.get('is_answer_key'):
            # 答案文件卷（「评分标准及参考答案」「（答案解析）」等）文本层没有题目区题号，不参与试卷对照（D262.4）
            _pairs, orig_verdict = [], 'answer_key'
        else:
            _pairs, orig_verdict = _oc.align_lines(lines, qs)
        _cov = {p[0]: (p[1], p[2]) for p in _pairs}
        for q in qs:
            q['_paper_no'], q['_cov'] = _cov.get(q['seq'], (None, 0.0))
        _nbad = sum(1 for q in qs if q['_cov'] < _oc.MINCOV)
        if orig_verdict in ('fail', 'few_bad'):
            orig_extra = '｜原卷对照：%d/%d 题对不上' % (_nbad, len(qs))
            print('[orig] 卷%d %s（%d/%d 题对不上）' % (rid, orig_verdict, _nbad, len(qs)))
    except Exception as _e:
        print('[orig] 卷%d 对照跳过：%s' % (rid, _e))
    n_ans = sum(1 for q in qs if q.get('has_answer'))
    status = 'parsed' if n_ans >= 1 else 'noanswer'
    # 质量分：答案覆盖 + 选项规整度 + 题量
    choice_qs = [q for q in qs if q['qtype'] in ('choice', 'multi')]
    sane = sum(1 for q in choice_qs if 2 <= len(q['options']) <= 5)
    opt_rate = (sane / float(len(choice_qs))) if choice_qs else 1.0
    ans_rate = n_ans / float(len(qs))
    q_rate = min(1.0, len(qs) / 10.0)
    quality = int(round((0.55 * ans_rate + 0.3 * opt_rate + 0.15 * q_rate) * 100))
    msg = '题目 %d，有答案 %d，文本 %d 字，质量 %d' % (len(qs), n_ans, text_len, quality) + orig_extra
    if trace:
        try:
            trace.end(len(qs), n_ans, status)
        except Exception:
            pass
    return status, qs, msg, quality


# ---------------- 多套卷（模拟卷 8 套、试卷一~八）逐套对齐 ----------------
SET_HEAD = re.compile(r'^\s*[^\n（）]{0,10}（[一二三四五六七八九十]+）\s*$')


def _mset_norm(s):
    return re.sub(r'\s+', '', s or '')


def _mset_label(s):
    m = re.search(r'（([一二三四五六七八九十]+)）', _mset_norm(s))
    return m.group(1) if m else None


def _join_hdr(lines):
    """把被拆行的题型说明拼回去：`一、单项选择题（本大题共` + `25` + `小题，每小题 2 分，共 50 分）`"""
    out, i, n = [], 0, len(lines)
    while i < n:
        l = lines[i] or ''
        if l.rstrip().endswith(('共', '共:', '共：')) and i + 1 < n and re.match(r'^\s*\d{1,2}\s*$', lines[i + 1] or ''):
            buf = l.rstrip() + lines[i + 1].strip()
            j = i + 2
            while j < n and '小题' not in buf and j < i + 4 and len(lines[j] or '') < 60:
                buf += lines[j].strip()
                j += 1
            out.append(buf)
            i = j
            continue
        out.append(l)
        i += 1
    return out


def try_multi_set(lines, subject='', unit_hint=''):
    """一份文件里装了好几套卷（地理（一）…（八））：按套切分、逐套对齐答案。

    只在结构清楚时接管：至少 2 个套标题 + 至少 2 个带套号的答案区。
    某套没有答案区时，那套只出题不出答案。整套识别失败返回 None，交回原来的解析。
    """
    lines = _join_hdr(lines)
    heads, seen = [], set()
    for i, l in enumerate(lines):
        lb = _mset_label(l)
        if lb and SET_HEAD.match(l or '') and lb not in seen:
            seen.add(lb)
            heads.append((i, lb))
    ans, seen2 = [], set()
    for i, l in enumerate(lines):
        lb = _mset_label(l)
        if lb and ('参考答案' in _mset_norm(l) or '答案与解析' in _mset_norm(l)) and lb not in seen2:
            seen2.add(lb)
            ans.append((i, lb))
    if len(heads) < 2 or len(ans) < 2:
        return None
    first_ans = ans[0][0]
    sets = [(lb, heads[k][0], heads[k + 1][0] if k + 1 < len(heads) else first_ans)
            for k, (i, lb) in enumerate(heads)]
    # 每套必须从「1．」重新起号（D16-P0）：教辅的「【例1】/【变式1-1】」在上游已被
    # _example_variant_numbering 统一编成 701…，看起来像"多套卷"，硬按套切会把答案区切走
    # （739465 实测：直接 parse_lines 79 题 11 答案，走本函数 68 题 0 答案）
    restart_ok = 0
    for lb, s0, e0 in sets:
        for l in lines[s0:e0]:
            m = NUM_LINE.match(l)
            if m:
                if int(m.group(1)) == 1:
                    restart_ok += 1
                break
    if restart_ok < 2:
        return None
    blocks = {}
    for k, (i, lb) in enumerate(ans):
        end = ans[k + 1][0] if k + 1 < len(ans) else len(lines)
        blocks.setdefault(lb, []).extend(lines[i:end])
    out = []
    for lb, s0, e0 in sets:
        al = blocks.get(lb) or []
        body = lines[s0:e0]
        if al:
            body = body + ['参考答案'] + al[1:]
        qs = parse_lines(body, unit_hint, subject, keep_num=True)
        if not qs:
            continue
        if al:
            left = [q for q in qs if not q.get('answer') and q['qtype'] in ('choice', 'multi')]
            letters = []
            for l in al:
                m = re.match(r'^\s*答案\s*[:：]?\s*((?:[A-Da-d]\s*){3,})\s*$', l or '')
                if m:
                    letters.extend(x.upper() for x in re.findall(r'[A-Da-d]', m.group(1)))
            if letters and len(letters) == len(left):
                for q, a in zip(left, letters):
                    q['answer'], q['has_answer'] = a, 1
        out.extend(qs)
    return out
