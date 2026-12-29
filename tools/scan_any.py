# -*- coding: utf-8 -*-
"""通用科目扫描：识别年级/册次/版本/城市 + 质量门，结果写 data/scan_<科目>.jsonl。

只用文本判断，不落图，速度快。
  python tools/scan_any.py 语文 英语 历史 道法 生物 地理 科学 化学
"""
import os, re, sys, json, time, hashlib, collections
from concurrent.futures import ProcessPoolExecutor

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
GRADES = [('七年级', ['七年级']), ('八年级', ['八年级']), ('九年级', ['九年级'])]

# 科目 → 关键词（用于在目录树里找到该科目的文件夹）
KEYS = {
    '语文': ['语文'], '英语': ['英语'], '历史': ['历史'], '道法': ['道法', '道德与法治'],
    '生物': ['生物'], '地理': ['地理'], '科学': ['科学'], '化学': ['化学'],
}
VER = [
    ('人教版（五四制）', r'人教\s*5?4'), ('沪科版（五四制）', r'沪科\s*5?4'),
    ('鲁科版（五四制）', r'鲁科\s*5?4'), ('沪教版（五四制）', r'沪教\s*5?4'),
    ('北师大版', r'北师大|北京师范'), ('华师大版', r'华师大|华东师范'),
    ('沪粤版', r'沪粤|粤沪'), ('沪科版', r'沪科'), ('沪教版', r'沪教'),
    ('苏科版', r'苏科'), ('苏教版', r'苏教'), ('浙教版', r'浙教'), ('冀教版', r'冀教'),
    ('湘教版', r'湘教'), ('鲁教版', r'鲁教(?!科)'), ('青岛版', r'青岛'), ('北京版', r'北京版'),
    ('教科版', r'教科版|教育科学'), ('人教版', r'人教'), ('仁爱版', r'仁爱'),
    ('外研版', r'外研'), ('译林版', r'译林'),
]
CITY = ['北京', '上海', '天津', '重庆', '河北', '山西', '辽宁', '吉林', '黑龙江', '江苏', '浙江',
        '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南', '广东', '广西', '海南', '四川',
        '贵州', '云南', '陕西', '甘肃', '青海', '宁夏', '新疆', '内蒙古', '西藏', '深圳', '广州',
        '珠海', '佛山', '东莞', '中山', '惠州', '江门', '汕头', '湛江', '肇庆', '长沙', '株洲',
        '衡阳', '岳阳', '武汉', '宜昌', '襄阳', '成都', '绵阳', '南充', '南京', '苏州', '无锡',
        '常州', '南通', '徐州', '扬州', '盐城', '杭州', '宁波', '温州', '嘉兴', '金华', '台州',
        '绍兴', '郑州', '洛阳', '南阳', '济南', '青岛', '潍坊', '烟台', '临沂', '淄博', '合肥',
        '芜湖', '蚌埠', '福州', '厦门', '泉州', '漳州', '石家庄', '唐山', '保定', '邯郸', '沈阳',
        '大连', '鞍山', '西安', '咸阳', '宝鸡', '南昌', '赣州', '九江', '南宁', '柳州', '桂林',
        '昆明', '曲靖', '贵阳', '遵义', '太原', '大同', '哈尔滨', '大庆', '长春', '呼和浩特',
        '包头', '兰州', '天水', '海口', '三亚', '乌鲁木齐', '银川', '西宁']
CITY_RE = re.compile('|'.join(sorted(CITY, key=len, reverse=True)))
CITY_PAREN = re.compile(r'[（(]\s*(%s)(?:市)?\s*卷?\s*[）)]' % CITY_RE.pattern)
BAD = re.compile(r'答题卡|答案卷|纯答案|听力材料|听力音频|单词表|词汇表|作文素材|课文|朗读')


def ver_of(rel, head):
    d = os.path.dirname(rel)
    for k, pat in VER:
        if re.search(pat, d):
            return k
    for k, pat in VER:
        if re.search(pat, head[:1200]):
            return k
    return ''


def city_of(name, rel):
    m = CITY_PAREN.search(name)
    if m:
        return m.group(1)
    if any(k in rel for k in ('中考', '模拟', '真题', '期末', '期中')):
        m2 = CITY_RE.search(name)
        if m2:
            return m2.group(0)
        for seg in rel.split('\\'):
            if any(k in seg for k in ('中考', '模拟', '真题')):
                m3 = CITY_RE.search(seg)
                if m3:
                    return m3.group(0)
    return ''


def grade_of(rel):
    for g, keys in GRADES:
        for k in keys:
            if k in rel:
                return g
    return ''


def term_of(rel):
    if '中考专项' in rel or '中考' in rel:
        return '中考'
    if re.search(r'上册|七上|八上|九上', rel):
        return '上册'
    if re.search(r'下册|七下|八下|九下', rel):
        return '下册'
    return ''


def one(args):
    subj, path, rel = args
    import textkit, parser
    name = os.path.basename(path)
    rec = {'rel': rel, 'name': name, 'subj': subj, 'grade': grade_of(rel), 'term': term_of(rel),
           'size': os.path.getsize(path), 'gate': '', 'msg': '', 'nq': 0, 'nans': 0,
           'tl': 0, 'ver': '', 'city': city_of(name, rel)}
    if BAD.search(name):
        rec['gate'] = 'skip'
        rec['msg'] = '答题卡/听力/词汇等非试卷'
        return rec
    try:
        lines, imgs = textkit.extract_text_lines(path, None, 'x', subsup=True)
    except Exception as e:
        rec['gate'] = 'failed'
        rec['msg'] = '抽取失败:' + str(e)[:60]
        return rec
    txt = '\n'.join(x if isinstance(x, str) else str(x) for x in lines)
    rec['tl'] = len(txt)
    if len(txt) < 300:
        rec['gate'] = 'scanned'
        rec['msg'] = '文本过少（扫描版/图片版）'
        return rec
    qs = parser.parse_lines(txt.split('\n'), '', subj) or []
    rec['nq'] = len(qs)
    rec['nans'] = sum(1 for q in qs if (q.get('answer') or '').strip())
    rec['ver'] = ver_of(rel, txt)
    if rec['nq'] < 5:
        rec['gate'] = 'noquestion'
        rec['msg'] = '只切出 %d 题' % rec['nq']
    elif rec['nans'] == 0:
        rec['gate'] = 'noanswer'
        rec['msg'] = '无标准答案'
    elif rec['nans'] / rec['nq'] < 0.3:
        rec['gate'] = 'noanswer'
        rec['msg'] = '答案太少 %d/%d' % (rec['nans'], rec['nq'])
    else:
        rec['gate'] = 'ok'
        rec['msg'] = '题 %d 答 %d' % (rec['nq'], rec['nans'])
    return rec


def collect(subj):
    keys = KEYS[subj]
    out = []
    for root, dirs, files in os.walk(SRC):
        if not any(any(k in d for k in keys) for d in [os.path.basename(root)] + dirs):
            # 当前目录和子目录都不是目标科目，剪枝
            if not any(any(k in d for k in keys) for d in dirs):
                continue
        rel_root = os.path.relpath(root, SRC)
        if not any(k in rel_root for k in keys):
            continue
        for f in files:
            if f.lower().endswith(('.docx', '.doc', '.pdf')):
                out.append((subj, os.path.join(root, f), os.path.join(rel_root, f)))
    return out


def main():
    subjs = sys.argv[1:]
    for subj in subjs:
        jobs = collect(subj)
        if not jobs:
            print('%s: 没找到文件' % subj)
            continue
        outp = os.path.join(ROOT, 'data', 'scan_%s.jsonl' % subj)
        t0 = time.time()
        n = 0
        cnt = collections.Counter()
        with open(outp, 'w', encoding='utf-8') as fh, ProcessPoolExecutor(6) as ex:
            for rec in ex.map(one, jobs, chunksize=8):
                fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
                cnt[rec['gate']] += 1
                n += 1
                if n % 200 == 0:
                    print('  %s %d/%d %.1fs' % (subj, n, len(jobs), time.time() - t0), flush=True)
        print('%s 完成 %d 份 %.0fs -> %s  %s' % (subj, n, time.time() - t0, outp, dict(cnt)), flush=True)


if __name__ == '__main__':
    main()
