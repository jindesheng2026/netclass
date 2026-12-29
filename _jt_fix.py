# -*- coding: utf-8 -*-
"""§155 解题思路混入题干：三题精修 + A1「解题技巧提炼」全库批量剥离
用法：
  python _jt_fix.py           # dry
  python _jt_fix.py --apply   # 落库
"""
import sys, os, json, re
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qjt_bak'
KW = [u'解题技巧提炼', u'解题方法提炼']
HAN = re.compile(r'[\u4e00-\u9fa5]')

def cut_block(stem):
    """截到第一个方法块关键词之前"""
    pos = -1
    for kw in KW:
        p = stem.find(kw)
        if p >= 0 and (pos < 0 or p < pos):
            pos = p
    if pos < 0:
        return None
    head = stem[:pos].rstrip(' \n\t\u3000')
    return head

# ---- 三题特判 ----
T216_ANL = (u'解：①勾股数是三个正整数的逆命题是三个正整数是勾股数，不成立，不符合题意；\n'
            u'②全等三角形的三条对应边分别相等的逆命题是三条边对应相等的三角形全等，成立，符合题意；\n'
            u'③如果两个实数相等，那么它们的平方相等的逆命题是如果两个实数的平方相等，那么这两个实数相等，'
            u'不成立，不符合题意；\n'
            u'④平行四边形的两组对角分别相等的逆命题是两组对角分别相等的四边形是平行四边形，成立，符合题意；\n'
            u'正确的有2个，\n'
            u'故选：B．')

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')

        if APPLY:
            c.execute('create table if not exists %s as select * from questions where 0' % BAK)

        changes = []   # (id, field, old, new, note)
        outs = []      # 出池

        # ---------- 三题 ----------
        # 1) #1849690 整条错位 → 出池
        r = c.execute('select stem from questions where id=1849690').fetchone()
        if r:
            outs.append((1849690, u'题干=学生版第10题、选项=解析版第1题、答案=别题、解析混3题，整条错位；同卷#1849691已有干净版本'))

        # 2) #2168652 选项D塞解析
        r = c.execute('select options,analysis,answer from questions where id=2168652').fetchone()
        if r:
            ops = json.loads(r[0] or '[]')
            if len(ops) == 4 and u'解：' in ops[3]:
                d = ops[3]
                i = d.find(u'解：')
                newd = d[:i].strip()
                newops = ops[:3] + [newd]
                changes.append((2168652, 'options', r[0], json.dumps(newops, ensure_ascii=False),
                                u'选项D末尾塞入整段解析，截到「解：」前'))
                changes.append((2168652, 'analysis', r[1], T216_ANL, u'解析从选项搬回 analysis'))

        # 3) #2140743 选项D挂解析切图
        r = c.execute('select options,images from questions where id=2140743').fetchone()
        if r:
            ops = json.loads(r[0] or '[]')
            if len(ops) == 4 and u'【IMG:' in ops[3]:
                newops = ops[:3] + [re.sub(r'\s*【IMG:[^】]*】', '', ops[3]).strip()]
                imgs = json.loads(r[1] or '[]')
                changes.append((2140743, 'options', r[0], json.dumps(newops, ensure_ascii=False),
                                u'选项D末尾挂了解析切图 p741820_p2_2.png（实为【答案】+【详解】截图）'))
                changes.append((2140743, 'images', r[1], '[]', u'删解析切图，非本题配图'))

        # ---------- A1 全库批量 ----------
        rows = c.execute(
            "select id,stem from questions where pickable=1 and (stem like '%解题技巧提炼%' or stem like '%解题方法提炼%')"
        ).fetchall()
        batch_strip = []
        batch_out = []
        for qid, stem in rows:
            if qid in (1849690, 2168652, 2140743):
                continue
            head = cut_block(stem or '')
            if head is None:
                continue
            # 出池判据：剥完所剩为空，或只剩一两个虚词、且没有任何小题标记/空格/数字
            if (not head) or (len(HAN.findall(head)) < 6 and not re.search(u'[（(0-9①-⑩_＝=]', head)):
                batch_out.append((qid, stem, head))
            else:
                batch_strip.append((qid, stem, head))

        print('A1 命中 %d 题 → 剥块 %d / 出池 %d' % (len(rows), len(batch_strip), len(batch_out)))
        print('\n-- 剥块前 12 条 --')
        for qid, old, new in batch_strip[:12]:
            print('\n #%d' % qid)
            print('  BEFORE: ' + old.replace('\n', ' ⏎ ')[:230])
            print('  AFTER : ' + new.replace('\n', ' ⏎ ')[:230])
        print('\n-- 出池前 8 条 --')
        for qid, old, new in batch_out[:8]:
            print('\n #%d head=%s' % (qid, new.replace('\n', ' ⏎ ')[:80]))
            print('  FULL: ' + old.replace('\n', ' ⏎ ')[:200])

        print('\n-- 三题特判 --')
        for ch in changes:
            print(' #%d %s' % (ch[0], ch[1]))
            print('   OLD: ' + (ch[2] or '').replace('\n', ' ⏎ ')[:200])
            print('   NEW: ' + (ch[3] or '').replace('\n', ' ⏎ ')[:200])
        print('\n-- 出池 --')
        for o in outs:
            print(' #%d %s' % (o[0], o[1]))

        if not APPLY:
            print('\n[dry] 未写库')
            return

        # ---------- 备份 ----------
        all_ids = [q for q, _, _ in batch_strip] + [q for q, _, _ in batch_out] + [o[0] for o in outs] + \
                  list({ch[0] for ch in changes})
        for qid in all_ids:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))

        # ---------- 剥块 ----------
        for qid, old, new in batch_strip:
            c.execute('update questions set stem=? where id=?', (new, qid))
        # ---------- 出池 ----------
        for qid, old, new in batch_out:
            c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where id=?", (u'题干只剩方法块，无本题主体', qid))
        for qid, note in outs:
            c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where id=?", (note, qid))
        # ---------- 字段级 ----------
        for qid, field, old, new, note in changes:
            c.execute('update questions set %s=? where id=?' % field, (new, qid))

        c.commit()
        print('\n[apply] 剥块 %d / 出池 %d / 字段修 %d / 备份 %s' % (
            len(batch_strip), len(batch_out) + len(outs), len(changes), BAK))

        # ---------- 导出清单 ----------
        import csv
        fn = r'E:\jin\netclass\data\export\解题思路混入题干_处置_20261214.csv'
        with open(fn, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['题号', '卷ID', '处置', '说明', '修复前题干', '修复后题干'])
            for qid in all_ids:
                r = c.execute('select q.id,q.resource_id,q.stem,q.pickable,q.txt_reason from questions q where q.id=?', (qid,)).fetchone()
                if not r:
                    continue
                act = u'出池' if r[3] == 0 else u'剥块/修字段'
                w.writerow([r[0], r[1], act, r[4] or '', '', ''])
        print('清单 → %s' % fn)

if __name__ == '__main__':
    main()
