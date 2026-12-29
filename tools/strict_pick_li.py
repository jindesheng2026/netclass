# -*- coding: utf-8 -*-
"""严格试卷口径：从「初中整理266」未入库文档里挑出 数理化 套卷，登记并出解析清单。

  python tools/strict_pick_li.py          # 预览
  python tools/strict_pick_li.py --run    # 写库 + 出 data/待解析_数理化_严格.csv
"""
import csv, os, re, sys, sqlite3, time
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.chdir(ROOT)
SRC = r'E:\BaiduNetdiskDownload\初中整理266'
DB = os.path.join(ROOT, 'data', 'app.db')

DOC = ('.doc', '.docx', '.pdf')
# 必须是「一套卷」：年份/考试场景/卷型标记
EXAM = re.compile(r'期末|期中|月考|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平'
                  r'|入学考|开学考|自主招生|单元(测试|检测|卷|过关|达标)|章节(测|检测|测试)'
                  r'|检测卷|测试卷|试卷|试题|调研卷|适应性')
# 教辅/非试卷（文件名或路径命中即弃）
JUNK = re.compile(r'讲义|教案|学案|导学|知识点|考点|清单|总结|归纳|梳理|背诵|提纲'
                  r'|计划表|学习计划|目录|说明|课件|课题|班会|家长会|答题卡|听力|词汇|单词表'
                  r'|作文|范文|素材|教材|电子课本|教师用书|实验册|举一反三|五三|全解|答案册|纯答案'
                  r'|参考答案|答案$|扫描|图片|截图|专题|专项|培优|压轴|提优|易错|微课|模板|手册'
                  r'|速记|思维导图|每日一练|天天练|课时|作业|同步练|课后练|周练')
# 无答案的版本直接不解析
NOANS = re.compile(r'学生版|原卷版|空白卷|无答案')
SUBJ_KEYS = [('数学', ('数学',)), ('物理', ('物理',)), ('化学', ('化学',))]
GRADE_KEYS = [('九年级', '九年级'), ('八年级', '八年级'), ('七年级', '七年级')]
CITY = ['北京', '上海', '天津', '重庆', '河北', '山西', '辽宁', '吉林', '黑龙江', '江苏', '浙江',
        '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南', '广东', '广西', '海南', '四川',
        '贵州', '云南', '陕西', '甘肃', '青海', '宁夏', '新疆', '内蒙古', '西藏', '深圳', '广州',
        '成都', '武汉', '南京', '苏州', '杭州', '宁波', '长沙', '郑州', '济南', '青岛', '合肥',
        '福州', '厦门', '西安', '南昌', '南宁', '昆明', '贵阳', '太原', '哈尔滨', '长春', '沈阳',
        '大连', '石家庄', '乌鲁木齐', '兰州', '海口', '银川', '西宁', '呼和浩特', '包头']
VER = [('沪教版（五四制）', r'沪教\s*5?4'), ('人教版（五四制）', r'人教\s*5?4'),
       ('北师大版', r'北师大|北京师范'), ('华师大版', r'华师大|华东师范'), ('沪科版', r'沪科'),
       ('沪粤版', r'沪粤|粤沪'), ('沪教版', r'沪教'), ('苏科版', r'苏科'), ('苏教版', r'苏教'),
       ('浙教版', r'浙教'), ('冀教版', r'冀教'), ('湘教版', r'湘教'), ('鲁教版', r'鲁教(?!科)'),
       ('青岛版', r'青岛'), ('北京版', r'北京版'), ('教科版', r'教科版|教育科学'),
       ('人教版', r'人教'), ('仁爱版', r'仁爱')]


def guess(rel, name):
    subj = ''
    for s, keys in SUBJ_KEYS:
        if any(k in rel or k in name for k in keys):
            subj = s
            break
    return subj


def pick():
    out = []
    for root, dirs, files in os.walk(SRC):
        rel_root = os.path.relpath(root, SRC)
        for f in files:
            if not f.lower().endswith(DOC):
                continue
            rel = os.path.join(rel_root, f)
            subj = guess(rel, f)
            if not subj:
                continue
            if not EXAM.search(f):
                continue
            tail = os.path.splitext(f)[0]
            if JUNK.search(f) or JUNK.search(rel_root):
                continue
            if NOANS.search(f):
                continue
            grade = ''
            for g, k in GRADE_KEYS:
                if k in rel:
                    grade = g
                    break
            if not grade and ('中考' in rel or '中考' in f):
                grade = '九年级'
            ver = ''
            for v, pat in VER:
                if re.search(pat, rel_root) or re.search(pat, tail):
                    ver = v
                    break
            city = ''
            for c in sorted(CITY, key=len, reverse=True):
                if c in tail:
                    city = c
                    break
            out.append({'rel': rel, 'name': f, 'subject': subj, 'grade': grade,
                        'edition': ver, 'city': city,
                        'path': os.path.join(SRC, rel), 'ext': os.path.splitext(f)[1].lower(),
                        'size': os.path.getsize(os.path.join(SRC, rel))})
    return out


def main():
    run = '--run' in sys.argv
    rows = pick()
    from collections import Counter
    print('严格口径命中 %d 卷' % len(rows))
    print('  科目:', dict(Counter(r['subject'] for r in rows)))
    print('  年级:', dict(Counter(r['grade'] or '(空)' for r in rows)))
    print('  扩展:', dict(Counter(r['ext'] for r in rows)))
    print('  版本:', dict(Counter(r['edition'] or '(空)' for r in rows).most_common(10)))
    print('  城市:', dict(Counter(r['city'] or '(空)' for r in rows).most_common(8)))
    for r in rows[:12]:
        print('   ', r['subject'], r['grade'], '|', r['name'][:60])

    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    exist = {x[0] for x in db.execute("select path from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%'")}
    todo = [r for r in rows if r['path'] not in exist]
    print('已入库 %d，待登记 %d' % (len(rows) - len(todo), len(todo)))
    if not run:
        print('（dry，未写库）'); return

    now = time.time()
    todo.sort(key=lambda r: r['path'])
    db.executemany("""insert into resources
        (path,name,ext,size,mtime,stage,grade,subject,category,edition,city,year,
         is_exam,parse_status,question_count,answer_count)
        values (?,?,?,?,?,?,?,?,?,?,?,?,1,'pending',0,0)""",
        [(r['path'], r['name'], r['ext'], r['size'], now, '初中', r['grade'], r['subject'],
          '试卷', r['edition'], r['city'], '') for r in todo])
    db.commit()
    ids = {}
    for r in db.execute("select id, path from resources where parse_status='pending' and stage='初中'"):
        ids[r['path']] = r['id']
    out = os.path.join(ROOT, 'data', '待解析_数理化_严格.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'name', 'path', 'ext', 'size'])
        for r in todo:
            rid = ids.get(r['path'])
            if rid:
                w.writerow([rid, r['name'], r['path'], r['ext'], r['size']])
    print('清单 -> %s' % out)
    db.close()


if __name__ == '__main__':
    main()
