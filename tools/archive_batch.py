# -*- coding: utf-8 -*-
"""把「初中整理266」这批合格试卷原件归档到 D 盘，按 年级/学科/类别/城市或版本 分目录。

只归档：
  - 来源在本批目录内
  - parse_status = parsed 且 answer_count > 0（有标准答案）
  - 类别属于试卷类（排除讲义、教辅整书、答题卡、其他）
年级/版本/城市优先用库里的字段，缺了从路径和文件名补。

  python tools/archive_batch.py            # 预览
  python tools/archive_batch.py --run      # 执行
"""
import os, re, sys, csv, shutil, sqlite3, collections

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
SRC = r'E:\BaiduNetdiskDownload\初中整理266'
DST = r'D:\资料库\01 教学资源\初中'
LIST = os.path.join(ROOT, 'data', 'export', '归档清单_初中批.csv')

PAPER_CATS = ('统考真题', '中考真题', '模拟卷', '单元测试')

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
# 只有和「卷/考/考纲」同现时才认城市，避免「北京师范大学」被当成北京
CITY_CTX = re.compile(r'(%s)(?:市)?\s*[（(]?[^（()）]{0,6}(?:卷|中考|一模|二模|三模|期末|期中|联考|统考|调研|质检|诊断)'
                      % '|'.join(sorted(CITY, key=len, reverse=True)))
CITY_PAREN = re.compile(r'[（(]\s*(%s)(?:市)?\s*卷?\s*[）)]' % '|'.join(sorted(CITY, key=len, reverse=True)))

VER = [
    ('人教版（五四制）', r'人教\s*5?4|人教版五四'),
    ('沪科版（五四制）', r'沪科\s*5?4'),
    ('鲁科版（五四制）', r'鲁科\s*5?4'),
    ('沪教版（五四制）', r'沪教\s*5?4'),
    ('北师大版', r'北师大|北京师范'),
    ('华师大版', r'华师大|华东师范'),
    ('沪粤版', r'沪粤|粤沪'),
    ('沪科版', r'沪科'),
    ('沪教版', r'沪教'),
    ('苏科版', r'苏科'),
    ('苏教版', r'苏教'),
    ('浙教版', r'浙教'),
    ('冀教版', r'冀教'),
    ('湘教版', r'湘教'),
    ('鲁教版', r'鲁教(?!科)'),
    ('青岛版', r'青岛版|青岛'),
    ('北京版', r'北京版'),
    ('教科版', r'教科版|教育科学'),
    ('人教版', r'人教'),
    ('通用版', r'通用'),
]

CAT_FIX = {
    '统考真题': '统考真题', '中考真题': '中考真题', '模拟卷': '模拟卷',
    '单元测试': '单元测试', '同步练': '同步练', '专项训练': '专项训练',
}


def cat_of(r):
    """按卷名重排类别：中考专项里的「专题/同步/单元」不是统考真题。"""
    n = r['name'] or ''
    p = r['path'] or ''
    if re.search(r'答题卡|答案卷|纯答案', n):
        return '答题卡'
    if re.search(r'必刷题|一遍过|五三|教材全解|整书|全册|同步练习册', n):
        return '教辅整书'
    if re.search(r'讲义|学案|教案|知识清单|知识梳理|知识点|思维导图|复习提纲|背记|归纳|清单', n):
        return '讲义'
    if re.search(r'一模|二模|三模|模拟|联考|适应性|调研|质检|诊断', n):
        return '模拟卷'
    if re.search(r'中考真题|学业水平|会考|升学考试', n):
        return '中考真题'
    if re.search(r'期末|期中|统考', n):
        return '统考真题'
    if re.search(r'专题|专项|压轴|易错|微专题|题型|一轮|二轮|考点|挑战|培优|拔高', n):
        return '专项训练'
    if re.search(r'单元|章末|章节|月考|阶段', n):
        return '单元测试'
    if re.search(r'分层练习|一课一练|课时|课后|同步|每日一练|周练|练习', n):
        return '同步练'
    if re.search(r'专题|专项|压轴|一轮|二轮|考点', p):
        return '专项训练'
    if re.search(r'同步练习|课时|分层', p):
        return '同步练'
    if re.search(r'单元测试|章末|月考', p):
        return '单元测试'
    if re.search(r'模拟|一模|二模', p):
        return '模拟卷'
    if re.search(r'中考真题|真题分类', p):
        return '中考真题'
    if re.search(r'期末|期中', p):
        return '统考真题'
    return '其他'


def grade_of(r):
    g = (r['grade'] or '').strip()
    if g in ('七年级', '八年级', '九年级'):
        return g
    p = (r['path'] or '') + '/' + (r['name'] or '')
    for pat, g2 in ((r'七年级|七上|七下|初一|7年级', '七年级'),
                    (r'八年级|八上|八下|初二|8年级', '八年级'),
                    (r'九年级|九上|九下|初三|9年级', '九年级')):
        if re.search(pat, p):
            return g2
    return '未标注年级'


def ver_of(r):
    e = (r['edition'] or '').strip()
    if e and e not in ('未标注版本',):
        return e
    p = (r['path'] or '') + ' / ' + (r['name'] or '')
    for k, pat in VER:
        if re.search(pat, p):
            return k
    return '通用'


VER_WORD = re.compile(r'北京版|北师大|华师大|华东师范|北京师范')


def city_of(r):
    c = (r['city'] or '').strip()
    if c:
        return c
    n = r['name'] or ''
    p = r['path'] or ''
    m = CITY_PAREN.search(n) or CITY_CTX.search(n)
    if m:
        return m.group(1)
    # 「XX市 / XX省」显式写法（先看文件名，再看目录）
    for text in (n, p):
        for mm in re.finditer(r'([\u4e00-\u9fff]{2,3})(?:市|省)', text):
            cand = mm.group(1)
            if cand in CITY and not (cand == '北京' and VER_WORD.search(text)):
                return cand
    # 裸城市名兜底（限中考/模拟/真题类目录下）
    if any(k in p for k in ('中考', '模拟', '真题', '期末', '期中')):
        m3 = CITY_RE.search(n)
        if m3 and not (m3.group(0) == '北京' and VER_WORD.search(n)):
            return m3.group(0)
    return '未标注城市'


def main():
    run = '--run' in sys.argv
    db = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
    db.row_factory = sqlite3.Row
    rows = db.execute("""select id,path,name,grade,subject,category,edition,city,
                                question_count,answer_count
        from resources
        where path like ? and parse_status='parsed'
          and coalesce(answer_count,0)>0 and coalesce(dup_of,0)=0
        order by subject, grade, id""", (SRC + '%',)).fetchall()

    keep, drop = [], []
    stat = collections.Counter()
    reclass = []
    for r in rows:
        cat = cat_of(r)
        if cat not in PAPER_CATS:
            stat['非试卷类:' + cat] += 1
            drop.append((r['name'], '类别=' + cat))
            continue
        if not os.path.exists(r['path']):
            stat['源文件缺失'] += 1
            drop.append((r['name'], '源文件不存在'))
            continue
        # 严格口径：答案覆盖率不足 30%（或不足 3 题）的卷不入资料库
        qn, an = r['question_count'] or 0, r['answer_count'] or 0
        if an < 3 or an < qn * 0.3:
            stat['答案不足'] += 1
            drop.append((r['name'], '答案 %d/%d 不足' % (an, qn)))
            continue
        if cat != (r['category'] or ''):
            reclass.append((cat, r['id']))
        g = grade_of(r)
        sub = city_of(r) if cat in ('统考真题', '中考真题', '模拟卷') else ver_of(r)
        dest = os.path.join(DST, g, r['subject'], cat, sub)
        keep.append((r['path'], r['name'], g, r['subject'], cat, ver_of(r), city_of(r),
                     r['question_count'], r['answer_count'], dest))
        stat['%s/%s' % (r['subject'], cat)] += 1

    print('有答案合格卷 %d，可归档 %d，放弃 %d' % (len(rows), len(keep), len(drop)))
    print('\n科目×类别：')
    for k, v in stat.most_common(20):
        print('  %-18s %d' % (k, v))
    print('\n目标目录（前 30）：')
    for d, v in collections.Counter(x[9] for x in keep).most_common(30):
        print('  %-64s %d' % (d.replace(DST, 'D:\\资料库\\01 教学资源\\初中'), v))
    print('\n总目标目录数 %d' % len(set(x[9] for x in keep)))
    print('年级分布:', dict(collections.Counter(x[2] for x in keep)))

    os.makedirs(os.path.dirname(LIST), exist_ok=True)
    with open(LIST, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['源文件', '文件名', '年级', '学科', '类别', '版本', '城市', '题数', '答案数', '归档目录', '状态'])
        for x in keep:
            w.writerow([x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], '已归档' if run else '待归档'])
        for n, why in drop:
            w.writerow(['', n, '', '', '', '', '', '', '', '', '放弃:' + why])
    print('清单 → %s' % LIST)

    if not run:
        print('\n（预览模式，未复制。加 --run 执行）')
        return
    ok = err = 0
    for x in keep:
        os.makedirs(x[9], exist_ok=True)
        t = os.path.join(x[9], x[1])
        if os.path.exists(t):
            base, ext = os.path.splitext(x[1])
            t = os.path.join(x[9], base + '_2' + ext)
        try:
            shutil.copy2(x[0], t)
            ok += 1
        except Exception as e:
            err += 1
            if err <= 5:
                print('  复制失败 %s: %s' % (x[1], e))
        if ok and ok % 500 == 0:
            print('  已复制 %d' % ok, flush=True)
    print('归档完成 %d 份，失败 %d' % (ok, err))


if __name__ == '__main__':
    main()
