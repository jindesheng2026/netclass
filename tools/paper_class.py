# -*- coding: utf-8 -*-
"""卷三分类器（结构口径：答案在题后 / 在文末 / 没有）
python tools/paper_class.py <文件路径>
"""
import os, re, sys, json, tempfile
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import textkit
IMG = re.compile(r'【IMG:[^】]*】')
QNUM = re.compile(r'(?m)^\s*(\d{1,3})\s*[．.、,)）]')
OPT = re.compile(r'[A-DＡ-Ｄ]\s*[．.、)）]')
ANS_SEC = re.compile(r'(?m)^\s*(参考答案|答案|答案与解析|答案及解析|参考答案与解析|答案与提示)\s*$')
ANS_IN = re.compile(r'（答案）|【答案】|答案\s*[:：]|答案\s*为')
ANA_IN = re.compile(r'【解析】|【分析】|【详解】|解析\s*[:：]|分析\s*[:：]|解答\s*[:：]')
SOLVE = re.compile(r'(?m)^\s*解\s*[:：]')
RESULT_ONLY = re.compile(r'(?m)^\s*(\d{1,3})\s*[．.、,)）]?\s*[A-D]\s*(?:$|[，,；;．.、])')


def feats_of_text(t):
    t = IMG.sub(' ', t)
    nchar = max(len(t), 1)
    lines = [x.strip() for x in t.split('\n') if x.strip()]
    nums = [int(x) for x in QNUM.findall(t)]
    qu = len(set(nums)) or 1
    opt = len(OPT.findall(t))
    short = sum(1 for x in lines if len(x) < 12)
    ms = list(ANS_SEC.finditer(t))
    pos = ms[0].start() if ms else nchar
    head = t[:pos]
    marks_head = len(ANS_IN.findall(head)) + len(SOLVE.findall(head)) + len(ANA_IN.findall(head))
    tail_result = len(RESULT_ONLY.findall(t[pos:])) if ms else 0
    q_head = len(set(int(x) for x in QNUM.findall(head)))
    opt_head = len(OPT.findall(head))
    return {
        'chars': nchar, 'q_uniq': qu, 'opt': opt, 'opt_per1k': round(opt / (nchar / 1000), 2),
        'ans_sec': len(ms), 'ans_pos': round(pos / nchar, 3),
        'marks_head': marks_head, 'marks_per_q': round(marks_head / qu, 2),
        'tail_result': tail_result, 'q_head': q_head, 'opt_head': opt_head,
        'char_per_q': int(nchar / qu), 'short_ratio': round(short / max(len(lines), 1), 3),
    }


def classify(t):
    f = feats_of_text(t)
    per_q, pos = f['marks_per_q'], f['ans_pos']
    if per_q >= 0.6:
        return {'cls': '教师版', 'sub': '题后带答案/解析', 'conf': min(1.0, 0.5 + per_q / 2), 'feats': f}
    if pos < 0.98 and (f['ans_sec'] or f['tail_result'] >= 3):
        # 答案区之前就是一张完整卷（题号成串 + 有选项）→ 是「试卷 + 文末答案」，属教师版；
        # 只有答案区前几乎没有题号，才是真的答案册。rid=740522 这类 .doc 教辅就是被误判成答案册、
        # 整卷 14 题 0 答案、再被 noanswer 闸清空的。
        if f['q_head'] >= 8 and f['opt_head'] >= 4:
            return {'cls': '教师版', 'sub': '答案集中文末', 'conf': 0.75, 'feats': f}
        return {'cls': '答案册', 'sub': '答案集中文末', 'conf': 0.8, 'feats': f}
    if per_q >= 0.3:
        return {'cls': '不确定', 'sub': '答案标记稀疏', 'conf': 0.0, 'feats': f}
    return {'cls': '学生版', 'sub': '题区无答案', 'conf': min(1.0, 1 - per_q / 0.6), 'feats': f}


if __name__ == '__main__':
    p = sys.argv[1]
    tmp = tempfile.mkdtemp()
    try:
        lines, _ = textkit.extract_text_lines(p, tmp, 'cls')
    finally:
        import shutil; shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({'file': os.path.basename(p), **classify('\n'.join(lines))}, ensure_ascii=False, indent=1))
