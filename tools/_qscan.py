import sys, re, os, json, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
cur = conn.cursor()
cur.execute("select id,resource_id,seq,qtype,stem,options,answer from questions")
from collections import Counter
bug = Counter(); samples = {}
def add(k, rid, qid, s):
    bug[k]+=1
    samples.setdefault(k, [])
    if len(samples[k])<3: samples[k].append((qid, (s or '')[:90].replace('\n',' ')))

WATER = re.compile(r'学科网|zxxk|菁优网|组卷网|21世纪教育|百度文库|道客巴巴|原创力文档|豆丁网|www\.|\.com')
META = re.compile(r'测试范围|考试范围|难度系数|命题人|命题学校|审核人|满分\s*[:：]|考试时间|答题时间|用时\s*[:：]|注意事项|绝密★启用前|试卷说明')
TAILBLANK = re.compile(r'[（(][\s\u3000]{1,6}[）)]\s*$')
DOUBLE = re.compile(r'  +|[\u3000]{2,}')
NUMDUP = re.compile(r'^\s*(\d{1,2})\s*[．.、]\s*\1\s*[．.、]')
ANSIN = re.compile(r'【答案】|【解析】|【详解】|【分析】|【点睛】|【考点】')
LABEL = re.compile(r'^\s*[A-DＡ-Ｄ]\s*[．.、:：)）]\s*')
for i,(qid, rid, seq, qt, stem, opts, ans) in enumerate(cur, 1):
    stem = stem or ''; ans = ans or ''; opts = opts or ''
    # 1 选项数量
    if qt == 'choice':
        try:
            arr = json.loads(opts) if opts.strip().startswith('[') else []
        except Exception:
            arr = []
        if len(arr) < 2:
            add('选项不足2个', rid, qid, stem)
        else:
            if any(LABEL.match(x or '') for x in arr):
                add('选项内嵌字母标签', rid, qid, arr[0])
            labs = [re.sub(r'【IMG:[^】]+】','',x or '').strip() for x in arr]
            if len(set(labs)) < len(labs) and any(labs):
                add('选项重复', rid, qid, labs[0])
        if ans and not re.fullmatch(r'[A-Dａ-ｄ]{1,4}', ans.strip()) and len(ans.strip()) <= 6:
            add('选择题答案不是字母', rid, qid, ans)
        if ans and re.fullmatch(r'[A-D]{1,4}', ans.strip()) and len(arr)>=2:
            if max(ord(c) for c in ans.strip()) - 64 > len(arr):
                add('答案字母超出选项数', rid, qid, ans+' | ' + stem)
    # 2 答案误抓题干
    a = ans.strip()
    if len(a) >= 8 and a in stem:
        add('答案混进题干', rid, qid, a)
    # 3 整卷答案表
    if re.fullmatch(r'[A-Da-d]{4,}', a):
        add('答案像整卷答案表', rid, qid, a)
    # 4 尾悬空括号
    if TAILBLANK.search(stem):
        add('题干尾悬空括号', rid, qid, stem[-40:])
    # 5 卷首元信息
    if META.search(stem):
        add('题干混入卷首说明', rid, qid, stem[:80])
    # 6 水印
    if WATER.search(stem) or WATER.search(opts):
        add('机构水印', rid, qid, stem[:80])
    # 7 答案区混入题干
    if ANSIN.search(stem):
        add('题干混入答案区标记', rid, qid, stem[-80:])
    # 8 双空格
    if DOUBLE.search(stem):
        add('双空格/全角空格', rid, qid, stem[:60])
    # 9 题号重复
    if NUMDUP.match(stem):
        add('题干题号重复', rid, qid, stem[:40])
print('扫描完成，题目总数', i)
for k,v in bug.most_common():
    print('%-14s %7d' % (k, v))
    for qid, s in samples.get(k, [])[:2]:
        print('      e.g. #%s %s' % (qid, s))
