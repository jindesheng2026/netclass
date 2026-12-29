# -*- coding: utf-8 -*-
"""题库题目质量巡检 v2：全库扫描前期出卷已暴露的缺陷，dry-run / --run 修复。
用法: python tools\qc_scan.py [--run]
"""
import sys, os, re, json, sqlite3, csv
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
OUT = r'E:\jin\netclass\data\export'

ANS_HEAD = re.compile(r'【(答案|解析|详解|分析|点睛|考点|解答|点评)】|【小题详解】|(?:^|\n)\s*(答案|解析|详解)\s*[:：]|解析\s*[:：]|答案\s*[:：]')
META_HEAD = re.compile(r'^\s*(测试范围|考试范围|难度系数|命题人|命题学校|审核人|满分|考试时间|答题时间|用时|注意事项|试卷说明)\s*[:：]', re.M)
JUNK_LECT = re.compile(r'【典型例题|★例题|★分析|★练习|★例\d|典型例题\d|例题精讲|【例\d】')
NUMDUP = re.compile(r'^\s*(\d{1,2})\s*[．.、]\s*(?=\1\s*[．.、])')
QLABEL = re.compile(r'^\s*([A-DＡ-Ｄ])\s*[．.、]\s*(\S.*)$')
WATER = re.compile(r'学科网|zxxk\.com|菁优网|组卷网|21世纪教育网|百度文库|道客巴巴|原创力文档|豆丁网')
SCOREMARK = re.compile(r'不得分|错别字')
SECHEAD = re.compile(r'[一二三四五六七八九]\s*[、．.]\s*(选择|填空|计算|解答|判断|作图|操作|应用|阅读|实验|简答|综合|分析|探究|写作|口语|听力)')
METASTEM = re.compile(r'^(命题范围|命题人|命题学校|命题单位|测试范围|考试范围|难度系数|审核人|满分|考试时间|答题时间|答卷时间|用时|注意事项|试卷说明|考试结束后|考试期间|考试开始|本试卷|本卷共|本卷共有|考生|请将试题答案|请将姓名|请将答案书写|将答案书写)|^(选择性必修|必修|第[一二三四五六]册|人教|苏教|北师大|沪教|粤教|湘教|鲁教)[^\n]{0,40}$')
BOILER = re.compile(r'更多深圳中考升学资讯[^。\n]*[。\n]?|可添加[^\n。]*微信[^\n。]*[。\n]?|第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页|\d+\s*/\s*\d+\s*更多|更多[^\n。]{0,12}资料[^\n。]*[。\n]?')

def issues(qt, stem, opts, ans):
    out = []
    s = stem or ''; a = (ans or '').strip()
    if not s.strip(): return [('R12_空题干', 'drop')]
    if JUNK_LECT.search(s): out.append(('R14_讲义残题', 'drop'))
    if META_HEAD.match(s): out.append(('R03_卷首说明成题', 'strip_meta'))
    m = ANS_HEAD.search(s)
    if m: out.append(('R01_题干混入答案区', 'trunc' if len(stem[:m.start()].strip()) >= 15 else 'drop'))
    if a and len(a) >= 6 and a == s.strip(): out.append(('R02_答案等于题干', 'drop'))
    arr = []
    if qt == 'choice':
        try: arr = json.loads(opts) if opts and opts.strip().startswith('[') else []
        except Exception: arr = []
        if len(arr) < 2: out.append(('R04_选项不足', 'drop'))
        else:
            if any(not (x or '').strip() for x in arr): out.append(('R05_空选项', 'drop'))
            elif len(set(arr)) < len(arr): out.append(('R05_选项重复', 'drop'))
            else:
                hits = [QLABEL.match(x or '') for x in arr]
                if all(hits) and [h.group(1).upper() for h in hits] == list('ABCD')[:len(arr)]:
                    out.append(('R08_选项内嵌字母', 'strip_label'))
        if a and re.fullmatch(r'[A-D]{1,4}', a) and len(arr) >= 2:
            if max(ord(c) for c in a) - 64 > len(arr): out.append(('R06_答案超选项', 'drop'))
        if a and len(a) <= 8 and not re.fullmatch(r'[A-Da-d]{1,4}', a) and arr:
            ca = re.sub(r'[\s。；;，,]+$', '', a)
            if ca in [re.sub(r'\s+','',x or '') for x in arr]:
                out.append(('R09_选择答案非字母', 'ans2letter'))
            else:
                out.append(('R09_选择答案非字母', 'drop'))
    if re.fullmatch(r'[A-Da-d]{4,}', a): out.append(('R07_整卷答案表', 'drop'))
    if NUMDUP.match(s): out.append(('R10_题号重复', 'strip_num'))
    if BOILER.search(s): out.append(('R15_排版垃圾', 'clean'))
    if SCOREMARK.search(s): out.append(('R18_答案卷评分标准', 'drop'))
    ms = SECHEAD.search(s)
    if ms and ms.start() > 15: out.append(('R19_题干串下一大题', 'trunc_sec' if len(s[:ms.start()].strip()) >= 15 else 'drop'))
    if METASTEM.match(s) and len(s.strip()) < 30 and not re.search(r'[？?（(]', s):
        out.append(('R16_元信息残题', 'drop'))
    if re.match(r'^\s*(?:\d{1,2}\s*[．.、]\s*){3,}', s) and re.search(r'[A-Za-z]', s):
        out.append(('R20_题号刷屏乱码', 'drop'))
    if re.fullmatch(r'[0-9０-９\s．.、]+', s.strip()) and len(s.strip()) < 25:
        out.append(('R17_纯数字乱码', 'drop'))
    if WATER.search(s) and len(s.strip()) < 40: out.append(('R13_水印残题', 'drop'))
    return out

def main():
    conn = sqlite3.connect(DB); conn.text_factory = str
    cur = conn.cursor()
    cur.execute("select id,resource_id,seq,qtype,stem,options,answer,pickable from questions")
    from collections import Counter
    cnt = Counter(); actcnt = Counter(); rows = []
    for qid, rid, seq, qt, stem, opts, ans, pk in cur:
        if pk == 0: continue
        for code, act in issues(qt, stem, opts, ans):
            cnt[code] += 1; actcnt[act] += 1; rows.append((qid, rid, qt, code, act))
    print('命中题目（去重）', len({r[0] for r in rows}), '命中条次', len(rows))
    for k, v in cnt.most_common(): print('  %-20s %7d' % (k, v))
    print('动作', dict(actcnt))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, '题库质检_明细_20261205.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['题目id','资源id','题型','缺陷码','动作']); w.writerows(rows)
    if not RUN:
        print('dry-run 结束'); return
    ids = sorted({r[0] for r in rows})
    cur.execute("drop table if exists questions_qc_bak_20261205")
    cur.execute("create table questions_qc_bak_20261205 as select * from questions where 0")
    for i in range(0, len(ids), 800):
        ch = ids[i:i+800]
        cur.execute('insert into questions_qc_bak_20261205 select * from questions where id in (%s)' % ','.join('?'*len(ch)), ch)
    conn.commit(); print('已备份', len(ids), '行 -> questions_qc_bak_20261205')
    pri = {'drop':0,'strip_meta':1,'trunc':2,'trunc_sec':3,'strip_label':4,'strip_num':5,'clean':6,'ans2letter':7}
    best = {}
    for qid, rid, qt, code, act in rows:
        if qid not in best or pri[act] < pri[best[qid][0]]: best[qid] = (act, code)
    cur.execute('select id,qtype,stem,options,answer from questions where id in (%s)' % ','.join('?'*len(ids)), ids)
    data = {r[0]: r for r in cur.fetchall()}
    nf = nd = 0
    for qid, (act, code) in best.items():
        _, qt, stem, opts, ans = data[qid]
        stem = stem or ''; opts = opts or ''; ans = ans or ''
        if act == 'drop':
            cur.execute('update questions set pickable=0 where id=?', (qid,)); nd += 1
        elif act == 'trunc':
            m = ANS_HEAD.search(stem); s2 = stem[:m.start()].rstrip()
            if len(s2) < 8: cur.execute('update questions set pickable=0 where id=?', (qid,)); nd += 1
            else: cur.execute('update questions set stem=? where id=?', (s2, qid)); nf += 1
        elif act == 'strip_meta':
            s2 = META_HEAD.sub('', stem)
            m2 = re.search(r'(?:^|\n)\s*\d{1,2}\s*[．.]', s2)
            if META_HEAD.match(stem) and m2 and m2.start() > 0: s2 = s2[m2.start():].lstrip('\n ')
            s2 = s2.strip()
            if len(s2) < 8: cur.execute('update questions set pickable=0 where id=?', (qid,)); nd += 1
            else: cur.execute('update questions set stem=? where id=?', (s2, qid)); nf += 1
        elif act == 'strip_label':
            arr = json.loads(opts)
            arr2 = [QLABEL.sub(r'\2', x or '', count=1).strip() for x in arr]
            cur.execute('update questions set options=? where id=?', (json.dumps(arr2, ensure_ascii=False), qid)); nf += 1
        elif act == 'trunc_sec':
            ms2 = SECHEAD.search(stem); s2 = stem[:ms2.start()].rstrip() if ms2 else stem
            if len(s2) < 15: cur.execute('update questions set pickable=0 where id=?', (qid,)); nd += 1
            else: cur.execute('update questions set stem=? where id=?', (s2, qid)); nf += 1
        elif act == 'strip_num':
            cur.execute('update questions set stem=? where id=?', (NUMDUP.sub('', stem).strip(), qid)); nf += 1
        elif act == 'clean':
            s2 = BOILER.sub('', stem).strip()
            if len(s2) < 8: cur.execute('update questions set pickable=0 where id=?', (qid,)); nd += 1
            else: cur.execute('update questions set stem=? where id=?', (s2, qid)); nf += 1
        elif act == 'ans2letter':
            arr = json.loads(opts); ca = re.sub(r'[\s。；;，,]+$', '', ans.strip())
            idx = [i for i,x in enumerate(arr) if re.sub(r'\s+','',x or '') == ca]
            cur.execute('update questions set answer=? where id=?', (chr(65+idx[0]), qid)); nf += 1
    conn.commit(); print('修复 %d，摘除 %d' % (nf, nd))
    conn.close()

if __name__ == '__main__':
    main()
