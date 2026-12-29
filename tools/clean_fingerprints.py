# -*- coding: utf-8 -*-
"""清理题干/解析里的机构标识与页眉页脚，清理前逐条留档。

判定原则（避免误伤正文）：
  1) 引流账号串：无条件删片段（"加XX微信：abc123"不可能是题目正文）
  2) 网址/域名：整行很短，或紧贴行尾（水印/页脚），才删
  3) 页码、版权、机构名、公司主体、招生广告：只认「整行几乎只有标识」
  4) 密封线：先删线体片段，剩余若还有题干内容就保留该行（避免连题干一起删）
  5) 逐条写留档表 + CSV，可逐字还原

用法：
  python tools/clean_fingerprints.py            # 只扫描
  python tools/clean_fingerprints.py --apply    # 留档后清理
  python tools/clean_fingerprints.py --undo     # 从留档还原
"""
import os
import re
import sys
import csv
import sqlite3
from datetime import datetime

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')
OUT = os.path.dirname(DB)
FIELDS = ('stem', 'analysis')

URL_RX = re.compile(r'(?:https?://|www\.)[A-Za-z0-9\-\._/?#=&%~]+', re.I)
DOMAIN_RX = re.compile(r'\b(?:[A-Za-z0-9\-]{2,20}\.)+(?:com|cn|net|org|edu|cc|top|vip)(?:\.cn)?\b', re.I)
LEAD_RX = re.compile(r'(?:更多[^\n。；]{0,22}?)?(?:请|可|欢迎|直接|快)?(?:添加|加|关注|扫码|扫描|长按|搜索)'
                     r'[^\n。；]{0,8}?(?:微信号|微信|公众号|QQ群|QQ|群)[^\n。；]{0,4}?[:：]?\s*[A-Za-z0-9_\-]{4,}')

# 密封线线体（含"密…封…线"中间夹点、空格、破折号，以及横线框）
SEAL_RX = re.compile(r'[\s\-－—…·\.]{0,40}(?:密[\s…·\.\-－—]{0,6}封[\s…·\.\-－—]{0,6}线'
                     r'|装[\s…·\.\-－—]{0,6}订[\s…·\.\-－—]{0,6}线)[\s\-－—…·\.]{0,40}'
                     r'|密封线内(?:不得|不要|不准)答题|装订线内(?:不得|不要|不准)答题')

EDU_STOP = re.compile(r'家庭教育|学校教育|义务教育|素质教育|应试教育|爱国(?:主义)?教育|思想教育|品德教育'
                      r'|职业教育|高等教育|基础教育|学前教育|特殊教育|成人教育|在线教育|教育公平|教育改革'
                      r'|教育发展|教育事业|教育子弟|进步教育|如何.{0,4}教育|教育.{0,4}的$|教育.*?主义')

# 已知教辅/题库品牌：无论嵌在哪，都只删品牌词本身，不删整行
BRAND_RX = re.compile(r'(?:学\s*而\s*思\s*(?:培优|网校)?|学而思培优|学而思网校|学而思|作业帮直播课|作业帮'
                      r'|猿辅导网课|猿辅导|新东方在线|新东方|21\s*cn\s*jy|绿色圃|学科网|菁优网|组卷网'
                      r'|21世纪教育网|二一教育|原创力文档|百度文库|豆丁网?|道客巴巴|教习网|中考网'
                      r'|无忧考网|高途|纳米盒|洋葱数学|一起作业)(?:教育|教育网|网校|\.?\s*com)?')
# 正文里绝不可能出现的版权短语，直接删片段
COPY_RX = re.compile(r'原创精品资源|独家享有版权|版权所有|侵权必究|违者必究|翻印必究')
# 水印乱码串：连续 4 个以上"学而思培优"字（OCR 把"学而思培优"打散成"而思培优而思培优"）
WM_RX = re.compile(r'(?:[学而思培优][\s·•\.]{0,2}){4,}')

LINE_RULES = [
    ('页码', re.compile(r'第[一二三四五六七八九十\d]+页(?:共[一二三四五六七八九十\d]+页)?'
                        r'|共[一二三四五六七八九十\d]+页|第\d+/\d+页')),
    ('绝密', re.compile(r'.*绝密.*启用前.*')),
    ('版权声明', re.compile(r'.*(?:版权所有|侵权必究|违者必究|翻印必究|不得转载|禁止转载).*')),
    ('机构名', re.compile(r'[\u4e00-\u9fa5]{2,10}(?:教育科技|教育集团|教育培训|教育咨询|文化传播|网络科技'
                          r'|信息技术|教研室|教研中心|命题中心|题库|网校)')),
    ('公司主体', re.compile(r'[\u4e00-\u9fa5]{2,14}(?:有限公司|股份公司)')),
    ('广告语', re.compile(r'(?=.*(?:教育|培训|辅导|升学|提分))(?=.*(?:小班|一对一|名师|报名|咨询|电话'
                          r'|微信|QQ|资料|真题|课程|培优)).{0,30}')),
    ('招生电话', re.compile(r'.*(?:课程咨询|咨询电话|报名热线|(?<!\d)400[-\s]?\d{3}[-\s]?\d{4}(?!\d)'
                          r'|(?<!\d)1[3-9]\d{9}(?!\d)).*')),
]
PAGE_BARE = re.compile(r'\d{1,3}\s+/\s+\d{1,3}')
LINE_MAX = 14
# 整行只由这些字组成 → 一定是水印乱码（OCR 把"学而思培优网校教育"拆散了）
WATERMARK_CHARS = set('学而思培优网校教育')


def core(s):
    return re.sub(r'[\s，。．、；：！？（）()【】\[\]＿_…\-—·•]', '', s)


def clean_text(v):
    removed, names, out = [], set(), []
    for ln in v.split('\n'):
        s = ln

        def _lead(m):
            removed.append(m.group(0))
            names.add('引流')
            return ''
        s = LEAD_RX.sub(_lead, s)

        for tag, rx in (('网址', URL_RX), ('域名', DOMAIN_RX)):
            pos = 0
            while True:
                m = rx.search(s, pos)
                if not m:
                    break
                if len(core(s)) <= 20 or len(s) - m.end() <= 4:
                    removed.append(m.group(0))
                    names.add(tag)
                    s = s[:m.start()] + s[m.end():]
                    pos = m.start()
                else:
                    pos = m.end()

        # 品牌词：只删词本身，行内其它内容保留
        def _brand(m):
            removed.append(m.group(0))
            names.add('机构名')
            return ''
        s = BRAND_RX.sub(_brand, s)

        def _copy(m):
            removed.append(m.group(0))
            names.add('版权声明')
            return ''
        s = COPY_RX.sub(_copy, s)

        def _wm(m):
            removed.append(m.group(0).strip())
            names.add('机构名')
            return ''
        s = WM_RX.sub(_wm, s)

        # 密封线：先削线体，剩下还有内容就留着
        if SEAL_RX.search(s):
            pieces = [x for x in SEAL_RX.findall(s)]
            s2 = SEAL_RX.sub('', s)
            if len(core(s2)) <= 6:
                removed.extend([x.strip() for x in pieces if x.strip()] or [ln.strip()])
                names.add('密封线')
                if s2 != ln and not core(s2):
                    continue
                continue
            else:
                removed.extend([x.strip() for x in pieces if x.strip()])
                names.add('密封线')
                s = s2

        c = core(s)
        # 整行都是水印字乱码
        if len(c) >= 4 and set(c) <= WATERMARK_CHARS and '教育' not in c:
            removed.append(ln.strip())
            names.add('机构名')
            continue
        hit = None
        if c and len(c) <= LINE_MAX:
            for name, rx in LINE_RULES:
                if not rx.fullmatch(c):
                    continue
                if name == '机构名' and EDU_STOP.search(c):
                    continue
                hit = name
                break
            if not hit and PAGE_BARE.fullmatch(s.strip()) and len(core(s)) <= 8:
                hit = '页码'
        if hit:
            names.add(hit)
            removed.append(ln.strip())
            continue
        if s != ln and not core(s):
            continue
        out.append(s if s.strip() else '')

    new = '\n'.join(out)
    if removed:
        new = re.sub(r'[ \t]{2,}', ' ', new)
        new = re.sub(r'\n{3,}', '\n\n', new).strip()
    return new, removed, names


def main():
    apply_ = '--apply' in sys.argv
    undo = '--undo' in sys.argv
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

    db.execute('''CREATE TABLE IF NOT EXISTS question_clean_archive(
        id INTEGER PRIMARY KEY AUTOINCREMENT, question_id INTEGER, field TEXT,
        before_text TEXT, removed TEXT, cleaned_at TEXT)''')
    db.execute('CREATE INDEX IF NOT EXISTS idx_qca_qid ON question_clean_archive(question_id)')
    db.commit()

    if undo:
        # 同一字段若被清理过多次，取最早那条（原始文本）还原
        rows = db.execute('''SELECT question_id, field, before_text FROM question_clean_archive
                             WHERE id IN (SELECT MIN(id) FROM question_clean_archive
                                          GROUP BY question_id, field)''').fetchall()
        for r in rows:
            f = 'stem' if r['field'] == 'stem' else 'analysis'
            db.execute('UPDATE questions SET %s=? WHERE id=?' % f, (r['before_text'], r['question_id']))
        db.execute('DELETE FROM question_clean_archive')
        db.commit()
        print('已从留档还原 %d 处字段' % len(rows))
        return

    hit = {n: 0 for n, _ in LINE_RULES}
    hit.update({'网址': 0, '域名': 0, '引流': 0, '密封线': 0})
    samples = {k: [] for k in hit}
    todo = []
    skipped = 0
    for q in db.execute('SELECT id, stem, analysis FROM questions'):
        rec = {}
        for f in FIELDS:
            v = q[f] or ''
            if not v:
                continue
            new, removed, names = clean_text(v)
            if not removed:
                continue
            # 安全阀：题干被清空说明命中整段正文，放弃该字段；除非原文本来就全是水印字
            if f == 'stem' and not core(new) and not (core(v) and set(core(v)) <= WATERMARK_CHARS):
                skipped += 1
                continue
            for n in names:
                hit[n] += 1
                if len(samples[n]) < 7:
                    samples[n].append(' | '.join(removed)[:110])
            rec[f] = (v, new, ' / '.join(removed)[:300])
        if rec:
            todo.append((q['id'], rec))

    print('===== 命中统计（字段数）=====')
    for k, v in hit.items():
        if v:
            print('  %-8s %6d' % (k, v))
    print('\n待清理：%d 题，%d 个字段（安全阀拦下 %d 处整段正文）' %
          (len(todo), sum(len(r) for _, r in todo), skipped))

    print('\n===== 将被删除的原文片段 =====')
    for k, v in samples.items():
        if v:
            print('\n[%s]' % k)
            for s in v[:6]:
                print('   ✂ %s' % s)

    if not apply_:
        print('\n[干跑] 未写库。加 --apply 执行。')
        db.close()
        return

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    bak = os.path.join(OUT, '_清理标识_留档.csv')
    n_f = 0
    with open(bak, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['question_id', 'field', 'removed', 'before_text', 'after_text'])
        for qid, rec in todo:
            for fld, (before, after, removed) in rec.items():
                w.writerow([qid, fld, removed, before, after])
                db.execute('INSERT INTO question_clean_archive(question_id,field,before_text,removed,cleaned_at)'
                           ' VALUES(?,?,?,?,?)', (qid, fld, before, removed, now))
                db.execute('UPDATE questions SET %s=? WHERE id=?' % fld, (after, qid))
                n_f += 1
    db.commit()
    print('\n已清理 %d 处字段，留档：%s' % (n_f, bak))
    print('留档表 question_clean_archive：%d 行，可 --undo 还原' %
          db.execute('SELECT COUNT(*) FROM question_clean_archive').fetchone()[0])
    db.close()


if __name__ == '__main__':
    main()
