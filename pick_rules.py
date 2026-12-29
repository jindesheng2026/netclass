# -*- coding: utf-8 -*-
"""可选题池规则 —— 全站唯一来源

组卷/练习抽题要排除的「题面垃圾」，过去是十几条 LIKE '%…%' 在查询里逐行算，
2.6 万候选要 3 秒多。现在物化成 questions.pickable：
  pickable=1 题面合格，可进自动组卷
  pickable=0 讲义段/残题/坏选项/缺条件/答案串进题干，不进自动组卷

改这里的规则后，必须重跑 tools/build_pickable.py（全量回填），否则新规则不生效。
资源级条件（internal_only、dup_of、quality、has_answer、subject、grade）仍留在查询里，
不物化——它们改一个资源就变，不适合固化到题目行。
"""


def cond(q='q', subject='r.subject'):
    """返回一条 SQL 布尔表达式：真 = 题面合格。q 是 questions 别名，subject 是学科列/占位符"""
    _ans = "COALESCE(%s.answer,'')" % q
    _ans_u = "upper(trim(%s))" % _ans
    _choice_rest = ("replace(replace(replace(replace(replace(%s,'A',''),'B',''),'C',''),'D',''),'E','')"
                    % _ans_u)
    _choice_n = "length(trim(%s)) - length(%s)" % (_ans_u, _choice_rest)
    _multi_clean = ("replace(replace(replace(replace(replace(%s,' ',''),'　',''),'、',''),'，',''),',','')"
                    % _ans_u)
    _multi_rest = ("replace(replace(replace(replace(replace(%s,'A',''),'B',''),'C',''),'D',''),'E','')"
                   % _multi_clean)
    _multi_n = "length(%s) - length(%s)" % (_multi_clean, _multi_rest)
    # 与 qa Q40 对齐：填空题的题干或答案里出现 (1)(2) 多小问都算（全角/半角/全角数字 1１ 2２）
    _sub1 = ("((%s.stem LIKE '%%（1）%%' OR %s.stem LIKE '%%(1)%%' OR %s.stem LIKE '%%（１）%%'"
             " OR %s.stem LIKE '%%(１)%%') OR (%s.answer LIKE '%%（1）%%' OR %s.answer LIKE '%%(1)%%'"
             " OR %s.answer LIKE '%%（１）%%' OR %s.answer LIKE '%%(１)%%'))") % ((q,) * 8)
    _sub2 = ("((%s.stem LIKE '%%（2）%%' OR %s.stem LIKE '%%(2)%%' OR %s.stem LIKE '%%（２）%%'"
             " OR %s.stem LIKE '%%(２)%%') OR (%s.answer LIKE '%%（2）%%' OR %s.answer LIKE '%%(2)%%'"
             " OR %s.answer LIKE '%%（２）%%' OR %s.answer LIKE '%%(２)%%'))") % ((q,) * 8)
    # 卷首须知/答题卡涂卡说明被当成一道题（2026-12-06 第 1 步补）。
    # 只在前 80 字里找，且「答题卡」类必须同时出现「涂黑/2B/填涂/作答/无效」，
    # 否则会误伤正文里说「把小方格涂黑」「用2B铅笔判断对错」的作图题（实测单用「涂黑」误伤 100+ 道真题）。
    _head = "substr(%s.stem,1,80)" % q
    _pure = ('答卷前', '保持卡面清洁', '缺考标记', '考生须知', '密封线', '考试结束后只交',
             '注意事项：', '注意事项:', '写在试卷上无效', '填涂在答题卡', '答在答题卡', '考生只交')
    _card = ('答题卡', '机读卡', '答题区', '信息点', '答题纸')
    _act = ('涂黑', '2B', '2 B', '涂填', '填涂', '作答', '无效', '选择题答')
    _notice = ("(" + " OR ".join("instr(%s,'%s')>0" % (_head, k) for k in _pure)
               + " OR ((" + " OR ".join("instr(%s,'%s')>0" % (_head, k) for k in _card) + ") AND ("
               + " OR ".join("instr(%s,'%s')>0" % (_head, k) for k in _act) + ")))")
    return ' AND '.join([
        # 资源没标科目（subject 为空/NULL）：按学科组卷取不到，等于死题。
        # 2026-12-05 收尾：池内 16,522 题（1,000 卷，多为「其他/专项训练」目录）一并出池，
        # 补科目的流程跑完、subject 写回后重新回填，这些题会自动回池，不用逐条放行。
        "COALESCE(trim(%s),'')<>''" % subject,
        # 题干被清空/过短
        "length(trim(%s.stem)) >= 8" % q,
        # 占位题干（解析时正文没抽出来，只剩一句提示）：任何位置出现都不是真题
        ("instr(%s.stem,'题干缺失')=0 AND instr(%s.stem,'题干为空')=0"
         " AND instr(%s.stem,'仅存答案')=0") % ((q,) * 3),
        # 卷首须知/答题卡涂卡说明单独成题（试卷说明被切成了一道「题」）
        ("NOT (length(%s.stem)<320 AND %s)" % (q, _notice)),
        # 题干长度上限按题型/学科给，别把材料长的真题当讲义段误杀
        ("length(%s.stem) <= CASE"
         " WHEN %s.qtype IN ('solve','proof','解答','计算') THEN 2500"
         " WHEN %s.qtype='fill' THEN 800"
         " WHEN %s.qtype IN ('judge','multi') THEN 600"
         " WHEN %s='数学' THEN 320"
         " ELSE 800 END") % (q, q, q, q, subject),
        # 讲义/教辅话术
        "%s.stem NOT LIKE '%%典型例题%%'" % q,
        "%s.stem NOT LIKE '%%知识梳理%%'" % q,
        "%s.stem NOT LIKE '%%方法点拨%%'" % q,
        "%s.stem NOT LIKE '%%考点归纳%%'" % q,
        "%s.stem NOT LIKE '%%例题%%'" % q,
        "%s.stem NOT LIKE '%%【例%%'" % q,
        # 长段落里既没有提问词也没有空——大概率是讲义段落
        # 2026-12-06 补两个真题信号（D191）：填空线「___」和选择题话术「下列…正确/错误」。
        # 实测踩本条被挡的题里，含 ___ 的 22,705 道抽样 12/12 是真题（讲义带 ___ 的仅 818 道）；
        # 含「下列+正确/错误」的 17,962 道同理。738609《中考考前最后一课》化学解析版
        # 85 道真题里有 19 道卡在这条上（题干是长材料，提问词只写在选项里）。
        ("NOT (length(%s.stem) > 150 AND %s.stem NOT LIKE '%%求%%' AND %s.stem NOT LIKE '%%计算%%'"
         " AND %s.stem NOT LIKE '%%解%%' AND %s.stem NOT LIKE '%%证明%%' AND %s.stem NOT LIKE '%%化简%%'"
         " AND %s.stem NOT LIKE '%%判断%%' AND %s.stem NOT LIKE '%%？%%' AND %s.stem NOT LIKE '%%?%%'"
         " AND %s.stem NOT LIKE '%%（%%）' AND %s.stem NOT LIKE '%%（ ）%%'"
         " AND %s.stem NOT LIKE '%%___%%'"
         " AND NOT (%s.stem LIKE '%%下列%%' AND (%s.stem LIKE '%%正确%%' OR %s.stem LIKE '%%错误%%')))")
        % ((q,) * 15),
        # 说“如图/图中/图示”却没有图（2026-12-15 D432：去掉 images 非空就放行的口子——
        # 那些题的 images 数组里有图，但题干从未插 【IMG:】，前端题干区照样空白）。
        # 2026-12-29 修正误杀：图片在 options 里（选项图选择、物理装置图）是正常形态，
        # 只看 stem 没有 【IMG:】 会把 228+ 道正常选项图题判成无图。
        ("NOT ((%s.stem LIKE '%%如图%%' OR %s.stem LIKE '%%图中%%' OR %s.stem LIKE '%%图示%%')"
         " AND %s.stem NOT LIKE '%%【IMG:%%' AND COALESCE(%s.options,'') NOT LIKE '%%【IMG:%%')")
        % (q, q, q, q, q),
        # 答案字段只有占位词（略/见解析）：有答案标记但实际无法判分（2026-12-15 D432，3,213+189 题）
        ("trim(COALESCE(%s.answer,'')) NOT IN ('略','见解析','答案略','无','/','见详解','详见解析',"
         "'详见详解','答案见解析','解析见答案','见答案','见解答','-','—','--','\\\\','无答案')"
         " AND %s.answer NOT LIKE '%%见解析%%' AND %s.answer NOT LIKE '%%见详解%%'"
         " AND %s.answer NOT LIKE '%%见解答%%' AND %s.answer NOT LIKE '%%详见详解%%'") % (q, q, q, q, q),
        # 题型必须是四种标准题型：multi/other 组卷与判分链路都不认（2026-12-15 D432）
        # 2026-12-29：app 的 KIND_WHERE/qkind/exam/grader 都支持 multi，pick_rules 不能一边
        # 说 multi 不可用、一边让它留在池里；统一为五种标准题型。
        "%s.qtype IN ('choice','fill','judge','solve','multi')" % q,
        # 选项坏了 / 缺条件（由 mark_opt_row.py、mark_ans_over.py、mark_cond_bad.py 打标）
        "COALESCE(%s.opts_bad,0)=0" % q,
        "COALESCE(%s.cond_bad,0)=0" % q,
        # 选择题答案必须是 A–E 单字母（不能 AB/ABC，那是多选或异常答案）；
        # 多选答案允许 1–5 个 A–E（逗号/顿号分隔可）；判断题单独校验；空答案（has_answer=1）出池
        ("NOT (%s.qtype='choice' AND COALESCE(%s.has_answer,0)=1 AND trim(%s)<>''"
         " AND (%s <> 1 OR %s <> ''))")
        % (q, q, _ans, _choice_n, _choice_rest),
        ("NOT (%s.qtype='multi' AND COALESCE(%s.has_answer,0)=1 AND trim(%s)<>''"
         " AND (%s < 1 OR %s > 5 OR %s <> ''))")
        % (q, q, _ans, _multi_n, _multi_n, _multi_rest),
        ("NOT (%s.qtype IN ('choice','multi','judge','fill') AND COALESCE(%s.has_answer,0)=1"
         " AND trim(%s)='')") % (q, q, _ans),
        # 判断题答案必须是对/错一类；写成别的内容说明题型标错
        ("NOT (%s.qtype='judge' AND COALESCE(%s.has_answer,0)=1"
         " AND upper(trim(COALESCE(%s.answer,'')))"
         " NOT IN ('对','错','正确','错误','√','×','T','F','TRUE','FALSE','是','否'))")
        % ((q,) * 3),
        # 题干里出现解析/答案的残留话术
        ("(%s.stem NOT LIKE '%%见解析%%' AND %s.stem NOT LIKE '%%综上所述%%'"
         " AND %s.stem NOT LIKE '%%故答案为%%' AND %s.stem NOT LIKE '%%解析：%%')") % (q, q, q, q),
        # 一题挂 100 张以上碎片图（2026-12-07 放闸，D200）
        # 原阈值是 6 张，实测整批挡掉 21,968 道「仅卡这一条」的真题：数学解答 15,736、
        # 数学填空 3,433、物理解答 801、化学解答 249。抽样证明这些【IMG:】不是碎图，
        # 是分数线/根号/坐标系里的符号和小学口算题的每个算式各占一张，句子结构完整可读。
        # 图数与题干长度强正相关（图 21–30 张的题 100% 题干 ≥500 字，图 51–100 张的全部 ≥1500 字），
        # 没有「短题干 + 几十张图」的碎片情形。留 100 张硬上限，只挡未来可能出现的「整页切碎」。
        ("(length(%s.stem) - length(replace(%s.stem,'【IMG:',''))) / 6"
         " + (length(%s.stem) - length(replace(%s.stem,'【FIG:',''))) / 6 <= 100") % (q, q, q, q),
        # 题干本身就是解答/解析
        ("(%s.stem NOT LIKE '%%【详解】%%' AND %s.stem NOT LIKE '%%【解答】%%'"
         " AND %s.stem NOT LIKE '%%【分析】%%' AND %s.stem NOT LIKE '%%【点睛】%%'"
         " AND %s.stem NOT LIKE '原式=%%' AND %s.stem NOT LIKE '【答案】%%')") % ((q,) * 6),
        # 题干里混着整段答案/解析区（2026-12 全库体检：20,274 题命中，6,916 题曾可进卷，
        # 最极端一题 stem 71,998 字＝整卷答案。可截断的已在 fix_audit_20261204.py 截到标记前，
        # 这里挡住截不动的：整题就是答案、或标记出现在题干开头）
        ("(%s.stem NOT LIKE '%%参考答案%%' AND %s.stem NOT LIKE '%%[参考答案]%%'"
         " AND %s.stem NOT LIKE '%%【参考答案】%%' AND %s.stem NOT LIKE '%%答案与解析%%'"
         " AND %s.stem NOT LIKE '%%【解析】%%')") % ((q,) * 5),
        # 2026-12-29：填空大题下夹带 (1)(2) 多小问、解答题题干带填空线、题干混入分卷标题
        ("NOT (%s.qtype='fill' AND %s AND %s)") % (q, _sub1, _sub2),
        ("NOT (%s.qtype='solve' AND (%s.stem LIKE '%%\\_\\_\\_%%' ESCAPE '\\'"
         " OR %s.stem LIKE '%%＿＿%%' OR instr(%s.stem,'（）')>0 OR instr(%s.stem,'（　）')>0"
         " OR instr(%s.stem,'（ ）')>0 OR instr(%s.stem,'()')>0 OR instr(%s.stem,'( )')>0))")
        % ((q,) * 8),
        # 与 qa Q42 对齐的静态页码/试卷头（行内复杂试卷头由 pool_gate.content_problems 兜底）
        ("NOT (%s.stem LIKE '%%第%%页%%共%%页%%' OR %s.stem LIKE '%%绝密%%启用前%%'"
         " OR %s.stem LIKE '%%机密%%启用前%%' OR %s.stem LIKE '%%秘密%%启用前%%')") % ((q,) * 4),
        # 2026-12-05 全库题目体检补的题面缺陷（tools/qc_scan.py 同口径）
        # 答案/解析区没切干净：题干中段挂着【答案】【考点】【点评】，或开头就是「答案：」「解析：」
        ("(%s.stem NOT LIKE '%%【答案】%%' AND %s.stem NOT LIKE '%%【考点】%%'"
         " AND %s.stem NOT LIKE '%%【点评】%%' AND %s.stem NOT LIKE '%%【小题详解】%%'"
         " AND %s.stem NOT LIKE '答案：%%' AND %s.stem NOT LIKE '答案:%%'"
         " AND %s.stem NOT LIKE '解析：%%' AND %s.stem NOT LIKE '解析:%%')") % ((q,) * 8),
        # 卷首元信息被当成一道题（「测试范围：…」「难度系数：…」单独成题）
        ("(%s.stem NOT LIKE '测试范围：%%' AND %s.stem NOT LIKE '考试范围：%%'"
         " AND %s.stem NOT LIKE '难度系数：%%' AND %s.stem NOT LIKE '命题人：%%'"
         " AND %s.stem NOT LIKE '审核人：%%' AND %s.stem NOT LIKE '满分：%%'"
         " AND %s.stem NOT LIKE '考试时间：%%' AND %s.stem NOT LIKE '答题时间：%%'"
         " AND %s.stem NOT LIKE '注意事项：%%' AND %s.stem NOT LIKE '试卷说明：%%')") % ((q,) * 10),
        # 讲义例题话术（★例题/★分析/★练习 这类符号版本，前面只挡了中文「例题」）
        ("(%s.stem NOT LIKE '%%★例题%%' AND %s.stem NOT LIKE '%%★分析%%'"
         " AND %s.stem NOT LIKE '%%★练习%%' AND %s.stem NOT LIKE '%%例题精讲%%')") % ((q,) * 4),
        # 单选答案写成整卷答案串（CADB）——按 A–E 字母过滤识别不出来，按长度挡
        ("NOT (%s.qtype='choice' AND length(trim(COALESCE(%s.answer,''))) > 2)") % (q, q),
        # 答案/解析区文字没切干净（半角冒号变体「解析 :」「答案 :」）与卷首说明整句
        ("(%s.stem NOT LIKE '%%解析：%%' AND %s.stem NOT LIKE '%%解析 :%%'"
         " AND %s.stem NOT LIKE '%%答案：%%' AND %s.stem NOT LIKE '%%答案 :%%'"
         " AND %s.stem NOT LIKE '考试结束后%%' AND %s.stem NOT LIKE '考试期间%%'"
         " AND %s.stem NOT LIKE '命题范围%%' AND %s.stem NOT LIKE '本试卷%%'"
         " AND %s.stem NOT LIKE '考生%%')") % ((q,) * 9),
        # 只剩教材/章节范围、没有题干的独行元信息
        ("NOT (length(%s.stem)<40 AND %s.stem NOT LIKE '%%？%%' AND %s.stem NOT LIKE '%%?%%'"
         " AND (%s.stem LIKE '选择性必修%%' OR %s.stem LIKE '必修%%' OR %s.stem LIKE '第_册%%'"
         " OR %s.stem LIKE '人教%%' OR %s.stem LIKE '北师大%%' OR %s.stem LIKE '苏教%%'"
         " OR %s.stem LIKE '沪教%%' OR %s.stem LIKE '粤教%%' OR %s.stem LIKE '鲁教%%'"
         " OR %s.stem LIKE '湘教%%'))") % ((q,) * 13),
        # 答案卷的评分标准被当成题面（「（1 分，错别字不得分）」这类整段是评分答案）
        ("(%s.stem NOT LIKE '%%不得分%%' AND %s.stem NOT LIKE '%%错别字%%')") % (q, q),
        # 半角冒号变体（「C 解析:…」「答案:…」）与卷首「本卷共…」说明
        ("(%s.stem NOT LIKE '%%解析:%%' AND %s.stem NOT LIKE '%%答案:%%'"
         " AND %s.stem NOT LIKE '本卷共%%')") % ((q,) * 3),
        # 题号刷屏的扫描乱码（「5. 5. 5. ehT…」）
        ("NOT (%s.stem GLOB '[0-9]*' AND length(%s.stem)>10"
         " AND substr(%s.stem,1,12) LIKE '%%. %%. %%.%%')") % (q, q, q),
        # 人工判废名单（tools/load_manual_block.py 维护）：词汇表/讲义混入这类
        # 密度型缺陷没法用单一 LIKE 表达，靠名单表挡，回填时一并生效
        "NOT EXISTS (SELECT 1 FROM manual_block mb WHERE mb.qid=%s.id)" % q,
        # ---- 2026-12-05 组卷闸：全库实测仅这两条字符判据零误伤 ----
        # 题干含 U+FFFD 替换符：原 PDF 有字形但抽不出，61 题全真（其余 4 条候选判据实测纯误伤）
        "instr(%s.stem, char(65533))=0" % q,
        # 连续运算符「- + -」：式子被拆散后运算符挤在一起，59 题均为真塌陷
        "instr(%s.stem, '- + -')=0" % q,
        # 文本体检判废（D173，tools/_math_audit*.py、_pc_audit.py 维护）：
        # 根号/分数线在源 PDF 里是矢量图形，抽文本必然残缺，这类题留着也不能用
        "COALESCE(%s.txt_bad,0)=0" % q,
        # 2026-12-06 回退：曾加过「缺答案题不进池」的闸（先逐题 has_answer=1，后改卷级
        # 答案覆盖率 ≥80%），实测两种口径都把可考卷砍掉一半以上，按老师要求整条撤回，
        # 池子回到按题面质量取题；缺答案的题只在卷面上标「无答案」，不再出池。
    ])


# ---- 学段开关（2026-12-05）----
# 高中题按学段切池：默认只在小学+初中里抽题。高中题不删、不改 pickable、不出池，
# 只是不参与组卷；要开高中业务时把 settings.pool_stages 改成 "小学,初中,高中" 或 "all" 即可回来。
DEFAULT_STAGES = ('小学', '初中')


def parse_stages(value):
    """把 settings.pool_stages 的字符串解析成学段元组；返回空元组表示不限制"""
    if value is None:
        return DEFAULT_STAGES
    v = str(value).strip()
    if not v:
        return DEFAULT_STAGES
    if v.lower() in ('all', '*', '全部', '不限'):
        return ()
    parts = tuple(x.strip() for x in v.replace('，', ',').replace('、', ',').split(',') if x.strip())
    return parts or DEFAULT_STAGES


def stage_where(stages, alias='r'):
    """学段过滤条件；stages 为空返回空串（不过滤）"""
    if not stages:
        return ''
    vals = ','.join("'%s'" % s.replace("'", "''") for s in stages)
    return "COALESCE(trim(%s.stage),'') IN (%s)" % (alias, vals)


# 组卷查询直接拼这个（含资源级 internal_only/dup_of 与物化后的 pickable）
QUERY_WHERE = [
    "COALESCE(r.internal_only,0)=0",
    # 2026-12-05 收口：重复卷（dup_of 指向正本）一律不进组卷池。
    # 过去只有 app.py 手写 r.dup_of IS NULL，统计口径没跟上，导致 15,602 份重复卷下的
    # 119,838 道题在 pickable 里仍算「可挑」，池子数字虚高约 12 万。
    "COALESCE(trim(r.dup_of),'')=''",
    "q.pickable=1",
    # 2026-12-05 卷级闸：A/B 级公式失效卷不进组卷池（名单表 pool_block，tools/pool_block_build.py 维护）。
    # 与「整卷出池」的区别：题留在库、pickable 不动、统计不变，只是组卷跳过；
    # 整卷重解析或视觉重建完成后 update pool_block set active=0 where rid=?，立刻回池，不必重跑回填。
    ("NOT EXISTS (SELECT 1 FROM pool_block pb"
     " WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)"),
]
