# -*- coding: utf-8 -*-
"""题干里的解析/答案块识别与剥离，供解析器和存量清洗共用"""

import re

# 【分析】【解答】这类带括号的段头，出现即可切
BLOCK_HEAD = re.compile(
    r'【\s*(?:分析|解答|解析|详解|点睛|点评|思路点拨|解题思路|解题过程|解题点拨|考点|答案|小问)\s*】')

# 「思路点拨：」「解：」这类带冒号的段头，要在行首、句号后或两个空格之后，避免误伤正文
LABEL_HEAD = re.compile(
    r'(?:^|\n|。|\u3000|\s{2,})\s*(?:★\s*)?(?:考点|思路点拨|解题思路|解题过程|解题点拨|分析|解析|详解|点睛|点评|解答|答案|证明|解|答|错误解答|正确解答)\s*[：:]',
    re.M)

# 「故答案为 4」这类结论句，直接切
CONCLUSION = re.compile(r'(?:^|\n)\s*故答案为|。\s*故答案为|，\s*故答案为|,\s*故答案为|；\s*故答案为|故答案为\s*[：:]')

# 「答案解析」「试题解析」这类段头，不要求行首
DHEAD = re.compile(r'(?:答案解析|试题解析|考点解析|内容解析|答案与解析|试题详解)\s*[：:]?')

# 宽标记兜底：题干末句（。．）后接「考点：/分析：/解答：」，或行首「解：/答：」
WIDE_MARK = re.compile(r'【\s*(?:考点|分析|解答|解析|详解|点睛|点评|答案)\s*】|'
                       r'(?:^|\n)\s*(?:考点|分析|解答|解析|详解|点睛|点评|答案)\s*[：:]|'
                       r'(?:^|\n)\s*(?:解|答)\s*[：:]', re.M)


def _like_stem(head):
    """切出来的前半是否像题干（而不是答案的分步得分点/得分标注）"""
    head = head or ''
    if re.search(r'分[，,]', head) and not re.search(r'[？?]', head):
        return False
    if re.search(r'[？?]', head):
        return True
    if re.search(r'（\s{2,}）|\(\s{2,}\)|＿＿|____', head):
        return True
    if re.search(r'下列|如图|求|计算|化简|证明|选择|填空|判断|解方程|列式', head):
        return True
    # 陈述句题干：以句号/句点结尾且有一定长度
    if re.search(r'[。．]\s*$', head) and len(head) >= 15:
        return True
    # 长中文陈述句（去尾标点后仍成立）同样视为题干
    if len(re.findall(r'[\u4e00-\u9fff]', head)) >= 10:
        return True
    return False

WATERMARK = re.compile(
    r'[（(【\[【]\s*来\s*源\s*[:：][^）)】\]]{0,24}[）)】\]]|'
    r'【?\[\s*来\s*源\s*[:：]\s*ZXXK\s*[\]】]|'
    r'学科网[（(]?\s*ZXXK\.?COM\s*[）)]?\s*版权[所一]有|学科网[（(]\s*www\.?zxxk\.?com\s*[）)]|'
    r'www\.?zxxk\.?com|ZXXK\.COM|ZXXK|学科网|版权[所一]有|'
    r'[（(]\s*北京\s*[）)]?\s*股份有限公司|北京）股份有限公司|（北京）股份有限公司|'
    r'组卷网|菁优网|21世纪教育网|二一教育')

MULTI_SPACE = re.compile(r'[ \t]{2,}')


EMPTY_BRACKET = re.compile(r'【\s*】|\[\s*\]')


def strip_watermark(text):
    if not text:
        return text
    text = WATERMARK.sub('', text)
    text = EMPTY_BRACKET.sub('', text)
    try:
        import qmath
        text = qmath.normalize(text)
    except Exception:
        pass
    return text


def split_solution(text):
    """返回 (干净题干, 切下来的解析尾巴)"""
    if not text:
        return text, ''
    # 整题就是答案/解析段（分步得分标注 ≥2 且无问句）→ 题干清空，交由解析器丢弃
    if len(re.findall(r'（\s*\d+(?:\.\d+)?\s*分[，,）)]', text)) >= 2 \
            and not re.search(r'[？?]', text):
        return '', text
    hits = [m for m in (BLOCK_HEAD.search(text), LABEL_HEAD.search(text), CONCLUSION.search(text),
                        DHEAD.search(text)) if m]
    if hits:
        idx = min(hits, key=lambda x: x.start()).start()
    else:
        m2 = WIDE_MARK.search(text)
        if not m2:
            return text, ''
        idx = m2.start()
    if idx < 4:
        return '', text
    head = text[:idx].rstrip(' \t\r\n；;，,。．.）)】')
    tail = text[idx:].strip()
    if len(tail) < 2:
        return text, ''
    if not _like_stem(head):
        return '', text
    if len(head) < 4:
        return text, ''
    return head, tail


def pick_answer(tail):
    """从解析尾巴里抠一个能判分的短答案，抠不出来就返回空"""
    if not tail:
        return ''
    for pat in (r'故答案为\s*[：:]?\s*([^\n。；]{1,60})',
                r'正确解答\s*[：:]?\s*([^\n]{1,40})',
                r'【答案】\s*([^\n]{1,80})',
                r'(?:^|\n)\s*答案\s*[：:]\s*([^\n]{1,60})',
                r'故选\s*[：:]?\s*([A-H]{1,6})\b',
                r'^\s*([A-H]{1,6})\s*(?:[。\n]|$)'):
        m = re.search(pat, tail, re.M)
        if m:
            v = m.group(1).strip()
            v = re.sub(r'^[A-H][．.、]\s*', '', v)
            return v[:60]
    return ''


def clean_question(stem, answer='', analysis=''):
    """清洗一道题：去水印 + 切解析。返回 (stem, answer, analysis, tail)"""
    stem = strip_watermark(stem)
    answer = strip_watermark(answer or '')
    analysis = strip_watermark(analysis or '')
    head, tail = split_solution(stem)
    if tail:
        stem = head
        if not answer:
            answer = pick_answer(tail)
        if not analysis:
            analysis = tail[:1500]
        elif tail and tail not in analysis:
            analysis = (analysis + '\n' + tail)[:1500]
    stem = MULTI_SPACE.sub(' ', stem).strip()
    return stem, answer, analysis, tail



RELIC_TAIL = re.compile(r'^[^【\n]{0,8}[\s。，、,：:]{0,3}\s*(?:【\s*考点\s*】[\s\S]{0,40}?)?\s*'
                        r'(?:【\s*(?:分析|解答|解析|详解|点睛|点评)\s*】|解析\s*[：:]|分析\s*[：:]|详解\s*[：:]|故答案为)')
RELIC_START = re.compile(r'^(?:★\s*)?(?:解|答|证明|解析|分析|详解|点评|点睛|考点)\s*[：:]|^【\s*(?:分析|解答|解析|详解|考点|点睛|点评|答案)\s*】|^\s*故答案为')


def is_relic(stem):
    """只剩答案/解析、没有题干的残题"""
    s = (stem or '').strip()
    if not s or s.startswith('（题干缺失'):
        return False
    if RELIC_START.search(s):
        return True
    if RELIC_TAIL.match(s):
        return True
    # 英文单词/字母打头、紧跟【分析】这类段头的，也是答案残片
    m = BLOCK_HEAD.search(s) or re.search(r'(?:故答案为|解析\s*[：:]|分析\s*[：:])', s)
    if m and m.start() <= 20:
        prefix = s[:m.start()]
        if not re.search(r'[\u4e00-\u9fff]', prefix):
            return True
    return False


