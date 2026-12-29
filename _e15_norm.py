# -*- coding: utf-8 -*-
"""D409：答案差异先做「写法归一化」再比 —— 大量“不同”其实只是 ^ / 分数 / 角度写法不同
归一化：半角化 → ^n 转上标 → (a)/(b) 转 a/b → ∘ 转 ° → 去空白与标点
用法：python _e15_norm.py [--file xxx.json]
"""
import os, sys, re, json, glob, time, argparse, unicodedata
from fractions import Fraction

FW = {ord(f): ord(h) for f, h in zip('０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ＝＋－／（）＜＞％',
                                    '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz=+-/()<>%')}
SUPDEC = {'⁰': '^0', '¹': '^1', '²': '^2', '³': '^3', '⁴': '^4', '⁵': '^5',
          '⁶': '^6', '⁷': '^7', '⁸': '^8', '⁹': '^9', '⁺': '^+', '⁻': '^-'}
SPACE = re.compile(r'[\s\u3000]')
PUNCT = re.compile(r'[．。、，,；;:：　\'\"]')


def canon(s):
    """两侧统一到「^ 记法 + a/b 分数 + 去空白标点」再比，不看排版只看内容"""
    if not s:
        return ''
    s = str(s).translate(FW)
    s = SPACE.sub('', s)
    s = s.replace('－', '-').replace('―', '-').replace('—', '-').replace('﹣', '-')
    s = s.replace('∘', '°').replace('º', '°').replace('^°', '°')
    # 连续上标先合并，再统一成 ^digits
    s = re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+',
               lambda m: '^' + ''.join(SUPDEC.get(c, '')[-1] if SUPDEC.get(c, '') else c
                                      for c in m.group(0)), s)
    # (a)/(b) → a/b
    s = re.sub(r'\((?:[^()]{1,40})\)/\((?:[^()]{1,40})\)',
               lambda m: m.group(0)[1:-1].replace(')/(' , '/'), s)
    s = s.replace('、', '或').replace('，', '或')
    s = PUNCT.sub('', s)
    return s


def frac_eq(a, b):
    try:
        return abs(float(Fraction(a)) - float(Fraction(b))) < 1e-9
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file')
    a = ap.parse_args()
    p = a.file or sorted(glob.glob(r'data/export/replay_manualjudge_*.json'))[-1]
    d = json.load(open(p, encoding='utf-8'))
    tot, same, diff = 0, 0, []
    for v in d['vols']:
        for x in v['diffs']:
            if x['cls'] != '都像答案但不同':
                continue
            tot += 1
            ca, cb = canon(x['lib']), canon(x['box'])
            if ca == cb or frac_eq(ca, cb) is True:
                same += 1
            else:
                diff.append({'rid': v['id'], 'seq': x['src_seq'], 'qtype': x['qtype'],
                             'lib': x['lib'], 'box': x['box'], 'c_lib': ca, 'c_box': cb,
                             'stem': (x['stem'] or '')[:50]})
    print('都像答案但不同 %d 处：写法归一化后相同 %d 处（%.0f%%），仍不同 %d 处'
          % (tot, same, 100.0 * same / max(tot, 1), len(diff)))
    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '答案写法归一化_%s.json' % ts)
    json.dump({'at': ts, 'src': p, 'total': tot, 'same_after_canon': same,
               'still_diff': diff}, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→', fp)
    for i in diff[:12]:
        print('%s #%-3s %-5s 库=%s || 盒=%s' % (i['rid'], i['seq'], i['qtype'], i['c_lib'][:34], i['c_box'][:34]))


if __name__ == '__main__':
    main()
