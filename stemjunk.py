# -*- coding: utf-8 -*-
"""题干页脚行剥离（D252，解析规则 §80）。

吸附（§79）让题块尾部变长后，页脚/章节标题行会被整行拉进题干，表现为题干里
出现孤立的「页」「专题 05 …（学生版）」「题型十四 …」「8.2 整式乘法 分层练习（解析版）」
「公众号：…」这类行。这类行不是题目内容，留着只会污染检索、组卷和讲评。

做法：按行扫描，删掉**整行**匹配页脚特征的行，再压掉多余空行；不碰行内文字、
不改公式、不动答案。判据故意收窄（含汉字、长度 ≤60、行内不得含「例题/解答/
考查知识点/解：/答：」、出处括号行「（24-25 七年级下·…）」不删），宁可漏删不误删。
"""
import re

HAN = re.compile(u'[\u4e00-\u9fff]')
R_PAGE = re.compile(r'^(页|共\s*\d+\s*页|第\s*\d+\s*页)$')
R_SECT = re.compile(u'^(专题|第)\\s*\\d+\\s*(讲|课时|单元)?|^(题型|考点|知识点)\\s*[一二三四五六七八九十\\d]+')
R_BOOK = re.compile(u'(分层练习|预习讲义|专项练习|课后练习|课时练习|同步练习|提高训练|基础过关|能力提升|题型大通关|考点突破|当堂检测|全解全析|巩固练习|课后作业|专项突破|拓展提升)')
R_VER = re.compile(u'[（(]\\s*(学生版|解析版|教师版|教师用书|含答案|无答案)\\s*[）)]')
R_WM = re.compile(u'(公众号|微信号|QQ\\s*群|扫码|关注我们|资料库)')
R_PROTECT = re.compile(u'例题|点评|解答|考查知识点|解：|答：|证明：|题图')

MAX_LEN = 60
MAX_RATIO = 0.40


def junk_line(ln):
    """返回判据名；不是页脚行返回 None。"""
    s = (ln or '').strip()
    if not s or len(s) > MAX_LEN:
        return None
    if not HAN.search(s):
        return None
    if '【来源】' in s or '【IMG:' in s:
        return None
    if R_PROTECT.search(s):
        return None
    if re.search(u'[，,。；;]', s):            # 带逗号/句号的是正文行（知识点1形状 与大小不变， 相等…），不是标题
        return None
    if re.match(u'[（(]', s) and u'·' in s:      # 出处括号「（24-25 七年级下·江苏盐城·期中）」
        return None
    if R_PAGE.match(s):
        return '页'
    if R_BOOK.search(s):
        return '练习册'
    if R_VER.search(s):
        return '版本'
    if R_SECT.match(s) and len(s) <= 40:
        return '章节题组'
    if R_WM.search(s):
        return '水印'
    return None


def strip(stem):
    """删掉题干里的页脚整行；不满足安全条件时原样返回。"""
    s = stem or ''
    if u'\n' not in s:
        return s
    lines = s.split(u'\n')
    keep, dels = [], []
    for ln in lines:
        k = junk_line(ln)
        (dels if k else keep).append(k if k else ln)
    if not dels:
        return s
    if len(dels) > max(3, len(lines) * MAX_RATIO):   # 删太多说明判据跑偏，放弃
        return s
    nk = re.sub(u'\\n{3,}', u'\n\n', u'\n'.join(keep).strip())
    if len(nk) < 12:                                  # 删完没剩东西，放弃
        return s
    return nk


def scan(stem):
    """返回 (新题干, 被删行列表)；不满足安全条件返回 (原题干, [])。"""
    s = stem or ''
    if u'\n' not in s:
        return s, []
    kept = strip(s)
    if kept == s:
        return s, []
    out = [x.strip() for x in s.split(u'\n') if junk_line(x)]
    return kept, out
