# -*- coding: utf-8 -*-
"""题库组卷池健康只读审计（修复前后一键验收）。

只读打开 data/app.db（URI mode=ro + PRAGMA query_only=ON），不改任何表。
统计口径尽量与线上一致：
  · 现行 pick_rules.cond（直接调用 pick_rules.py，不复制粘贴规则）
  · 组卷内容闸 pool_gate.content_problems（答案纯图、占位答案、填空多小问、
    解答题带填空线、选择题多字母、页码页脚/分卷标记等）
  · 可组卷池模拟 app 的 eligible 条件：
      pickable=1、has_answer=1、question_quality.score>=60（无记录按 60）、
      settings.pool_stages 学段、非 dup、非 internal、非 manual_block、
      非 active pool_block
  · 卡密/智能组卷失效题号：paper_drafts、exams、make_papers 中缺失或
    pickable=0 的题号；make_batches 的批次内题号重复（只读计算，不重跑抽题）

用法：
  python tools/audit_pool_health.py
  python tools/audit_pool_health.py --json --out data/audit/baseline.json --sample 5
  python tools/audit_pool_health.py --fail-on-defects
  python tools/audit_pool_health.py --compare data/audit/baseline.json --fail-on-defects
  python tools/audit_pool_health.py --out data/audit/after.md   # 写 Markdown 摘要
"""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pick_rules  # noqa: E402
import pool_gate  # noqa: E402

TOOL_VERSION = "1.0"
DEFAULT_DB = os.path.join(ROOT, "data", "app.db")

VIOLATION_CATEGORIES = ("multi", "如图无图", "占位答案", "其他")

NAMED_POOL_DEFECTS = (
    "answer_image_only",
    "placeholder_answers",
    "fill_multi_subpart",
    "solve_blank_line",
    "choice_multi_letter",
)
NAMED_POOL_LABELS = {
    "answer_image_only": "答案纯图",
    "placeholder_answers": "占位答案",
    "fill_multi_subpart": "填空多小问",
    "solve_blank_line": "解答题带填空线",
    "choice_multi_letter": "选择多字母",
    "other_defects": "其他明显缺陷",
}

_IMG_TOKEN_ONLY_RE = re.compile(r"^(?:【(?:IMG|FIG):[^】]+】)+$")
_OPTION_PAGE_RE = re.compile(r"^第 [A-E] 个选项尾部混入页码")


# ---------------------------------------------------------------------------
# 纯函数（便于单测）
# ---------------------------------------------------------------------------

def _coerce_qid(x):
    if isinstance(x, bool):
        return None
    if isinstance(x, int):
        return x
    if isinstance(x, float) and x.is_integer():
        return int(x)
    if isinstance(x, str):
        s = x.strip()
        if s and (s.isdigit() or (s[0] == "-" and s[1:].isdigit())):
            try:
                return int(s)
            except ValueError:
                return None
    return None


def decode_question_ids(raw):
    """把 question_ids 字段解析成题号列表，返回 (ids, ok)。

    ok=False 表示非空但不是合法 JSON 列表；坏元素会被跳过，重复保留。
    """
    if raw is None:
        return [], True
    if isinstance(raw, (list, tuple)):
        data = raw
    else:
        s = str(raw).strip()
        if not s:
            return [], True
        try:
            data = json.loads(s)
        except Exception:
            return [], False
        if not isinstance(data, list):
            return [], False
    out = []
    for x in data:
        v = _coerce_qid(x)
        if v is not None:
            out.append(v)
    return out, True


def parse_question_ids(raw):
    """宽松解析题号列表（坏 JSON 返回 []）。"""
    return decode_question_ids(raw)[0]


def duplicate_summary(ids):
    """统计一组题号的重复情况（保留重复次数语义）。"""
    ids = list(ids or [])
    c = Counter(ids)
    return {
        "refs": len(ids),
        "unique_refs": len(c),
        "duplicate_occurrences": sum(v - 1 for v in c.values() if v > 1),
        "duplicate_qids": sum(1 for v in c.values() if v > 1),
        "duplicate_pairs": sum(v * (v - 1) // 2 for v in c.values() if v > 1),
        "max_repeat": max(c.values()) if c else 0,
    }


def classify_rule_violation(q):
    """把 pickable=1 但违反 pick_rules.cond 的题分到 multi/如图无图/占位答案/其他。

    按 multi -> 如图无图 -> 占位答案 -> 其他 的优先级互斥归类。
    """
    qtype = (q.get("qtype") or "").strip()
    if qtype == "multi":
        return "multi"
    stem = q.get("stem") or ""
    options = q.get("options") or ""
    if ("如图" in stem or "图中" in stem or "图示" in stem) \
            and "【IMG:" not in stem and "【IMG:" not in options:
        return "如图无图"
    if pool_gate.answer_is_placeholder(q.get("answer")):
        return "占位答案"
    return "其他"


def classify_content_problem(msg):
    """把 pool_gate.content_problems 的说明映射到审计分类键。"""
    m = (msg or "").strip()
    if m.startswith("答案纯图片"):
        return "answer_image_only"
    if m.startswith("占位答案"):
        return "placeholder_answers"
    if m.startswith("填空题题干含") or m.startswith("填空题答案含"):
        return "fill_multi_subpart"
    if m.startswith("解答题题干含填空线"):
        return "solve_blank_line"
    if m.startswith("单选题答案不是单个字母") or m.startswith("多选题答案"):
        return "choice_multi_letter"
    return "other_defects"


def problem_kind(msg):
    """把一条缺陷说明归一成稳定的分类名，用于明细汇总。"""
    s = (msg or "").strip()
    if s.startswith("单选题答案不是单个字母"):
        return "选择题答案不是单字母"
    if s.startswith("多选题答案"):
        return "多选题答案异常"
    if _OPTION_PAGE_RE.match(s):
        return "选项尾部混入页码"
    if "：" in s:
        return s.split("：", 1)[0]
    return s


def build_pool_conditions(conn, stages, include_qscore=True):
    """返回可组卷池 SQL 条件列表（不含参数）。"""
    conds = [
        "q.pickable=1",
        "q.has_answer=1",
        "COALESCE(r.internal_only,0)=0",
        "COALESCE(trim(r.dup_of),'')=''",
    ]
    if include_qscore and _table_exists(conn, "question_quality"):
        conds.append(
            "COALESCE((SELECT score FROM question_quality WHERE qid=q.id),60)>=60")
    if _table_exists(conn, "manual_block"):
        conds.append("NOT EXISTS (SELECT 1 FROM manual_block mb WHERE mb.qid=q.id)")
    if _table_exists(conn, "pool_block"):
        conds.append(
            "NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id "
            "AND COALESCE(pb.active,1)=1)")
    sw = pick_rules.stage_where(stages, "r")
    if sw:
        conds.append(sw)
    return conds


def defect_metrics(report):
    """从报告里提取闸门验收用的扁平数字指标。"""
    pv = report.get("pickable_violations") or {}
    pool = report.get("eligible_pool") or {}
    stale = report.get("stale") or {}
    pd = stale.get("paper_drafts") or {}
    ex = stale.get("exams") or {}
    mp = stale.get("make_papers") or {}
    mb = stale.get("make_batches") or {}
    return {
        "pickable_violations": pv.get("total", 0),
        "pool_rule_violations": pool.get("rule_violations", 0),
        "pool_active_sev2_flags": pool.get("active_sev2_flags", 0),
        "pool_answer_image_only": pool.get("answer_image_only", 0),
        "pool_placeholder_answers": pool.get("placeholder_answers", 0),
        "pool_fill_multi_subpart": pool.get("fill_multi_subpart", 0),
        "pool_solve_blank_line": pool.get("solve_blank_line", 0),
        "pool_choice_multi_letter": pool.get("choice_multi_letter", 0),
        "pool_other_defects": pool.get("other_defects", 0),
        "paper_drafts_invalid_refs": pd.get("refs_invalid", 0),
        "exams_invalid_refs": ex.get("refs_invalid", 0),
        "make_papers_invalid_refs": mp.get("refs_invalid", 0),
        "make_batches_duplicate_occurrences": mb.get(
            "within_batch_duplicate_occurrences", 0),
    }


def build_gate(report, fail_on_defects=False):
    metrics = defect_metrics(report)
    failing = [k for k, v in metrics.items() if v and v > 0]
    return {
        "fail_on_defects": bool(fail_on_defects),
        "has_defects": bool(failing),
        "failing": failing,
        "metrics": metrics,
        "exit_code": 1 if (fail_on_defects and failing) else 0,
    }


# ---------------------------------------------------------------------------
# 只读数据库辅助
# ---------------------------------------------------------------------------

def _table_exists(conn, name):
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone()
    return row is not None


def _columns(conn, table):
    try:
        return [r[1] for r in conn.execute('PRAGMA table_info("%s")' % table)]
    except sqlite3.Error:
        return []


def _chunks(seq, size=800):
    for i in range(0, len(seq), size):
        yield seq[i:i + size]


def connect_ro(db_path):
    """以 SQLite URI mode=ro 打开，并加 query_only 兜底，确保只读。"""
    p = os.path.abspath(db_path)
    uri = Path(p).as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=60)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    conn.execute("PRAGMA busy_timeout=60000")
    return conn


def _read_settings(conn):
    if not _table_exists(conn, "settings"):
        return {}
    try:
        return {r["key"]: r["value"] for r in
                conn.execute("SELECT key, value FROM settings")}
    except sqlite3.Error:
        return {}


def fetch_pickable_map(conn, qids):
    """批量查询题号 -> pickable；只返回存在的题号。"""
    out = {}
    qids = sorted(set(int(x) for x in qids))
    if not _table_exists(conn, "questions"):
        return out
    for chunk in _chunks(qids):
        ph = ",".join("?" * len(chunk))
        try:
            for r in conn.execute(
                    "SELECT id, pickable FROM questions WHERE id IN (%s)" % ph,
                    chunk):
                out[r[0]] = r[1]
        except sqlite3.Error:
            continue
    return out


def _file_sha256(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(65536), b""):
                h.update(block)
        return h.hexdigest()
    except OSError:
        return None


def _count(conn, table):
    if not _table_exists(conn, table):
        return 0
    try:
        return conn.execute('SELECT COUNT(*) FROM "%s"' % table).fetchone()[0]
    except sqlite3.Error:
        return 0


# ---------------------------------------------------------------------------
# 各块审计
# ---------------------------------------------------------------------------

def _sample_q(d, detail=""):
    return {
        "id": d.get("id"),
        "qtype": d.get("qtype"),
        "subject": d.get("subject"),
        "stage": d.get("stage"),
        "resource_id": d.get("resource_id"),
        "stem": ((d.get("stem") or "").replace("\n", " "))[:100],
        "answer": ((d.get("answer") or "").replace("\n", " "))[:80],
        "detail": detail[:200] if detail else "",
    }


def audit_pickable_violations(conn, sample=0):
    """pickable=1 但违反现行 pick_rules.cond 的题：总数、分类、池内分类、样例。"""
    cond = pick_rules.cond("q", "r.subject")
    sql = (
        "SELECT q.id, q.qtype, q.stem, q.options, q.answer, q.resource_id, "
        "r.subject, r.stage "
        "FROM questions q JOIN resources r ON r.id=q.resource_id "
        "WHERE q.pickable=1 AND NOT (%s) ORDER BY q.id" % cond
    )
    total = 0
    cats = Counter()
    by_id = {}
    samples = defaultdict(list)
    for row in conn.execute(sql):
        d = dict(row)
        qid = d["id"]
        cat = classify_rule_violation(d)
        total += 1
        cats[cat] += 1
        by_id[qid] = cat
        if sample and len(samples[cat]) < sample:
            samples[cat].append(_sample_q(d, cat))
    return {
        "total": total,
        "categories": {c: cats.get(c, 0) for c in VIOLATION_CATEGORIES},
        "_by_id": by_id,
        "_samples": {c: samples.get(c, []) for c in VIOLATION_CATEGORIES},
    }


def audit_eligible_pool(conn, stages, viol_by_id, sample=0):
    """可组卷池内：规则违规、active sev2、内容缺陷分类统计与样例。"""
    pool_conds = build_pool_conditions(conn, stages, include_qscore=True)
    has_flags = _table_exists(conn, "quality_flags")
    sev2_expr = (
        "EXISTS(SELECT 1 FROM quality_flags qf WHERE qf.qid=q.id "
        "AND qf.active=1 AND qf.sev=2)" if has_flags else "0")
    sev1_expr = (
        "EXISTS(SELECT 1 FROM quality_flags qf WHERE qf.qid=q.id "
        "AND qf.active=1 AND qf.sev=1)" if has_flags else "0")
    sql = (
        "SELECT q.id, q.qtype, q.stem, q.options, q.answer, q.has_answer, "
        "q.resource_id, r.subject, r.stage, %s AS sev2, %s AS sev1 "
        "FROM questions q JOIN resources r ON r.id=q.resource_id "
        "WHERE %s ORDER BY q.id" % (sev2_expr, sev1_expr, " AND ".join(pool_conds))
    )

    count = 0
    rule_violations = 0
    rule_cats = Counter()
    active_sev2 = 0
    active_sev1 = 0
    named = Counter()
    other_defects = 0
    any_content = 0
    kinds = Counter()
    diagnostics = Counter()
    samples = defaultdict(list)

    for row in conn.execute(sql):
        count += 1
        d = dict(row)
        qid = d["id"]
        vcat = viol_by_id.get(qid)
        if vcat is not None:
            rule_violations += 1
            rule_cats[vcat] += 1
        if d["sev2"]:
            active_sev2 += 1
        if d["sev1"]:
            active_sev1 += 1

        qd = {
            "id": qid,
            "qtype": d["qtype"],
            "stem": d["stem"],
            "options": d["options"],
            "answer": d["answer"],
            "has_answer": d["has_answer"],
        }
        probs = pool_gate.content_problems(qd)
        answer = qd["answer"] or ""
        if not answer.strip():
            if not any((p or "").strip() == "答案为空" for p in probs):
                probs.append("答案为空")

        cats = set()
        for p in probs:
            kinds[problem_kind(p)] += 1
            cats.add(classify_content_problem(p))
        if probs:
            any_content += 1
        for c in cats:
            if c == "other_defects":
                other_defects += 1
            else:
                named[c] += 1
            if sample and len(samples[c]) < sample:
                samples[c].append(_sample_q(d, "；".join(probs)))

        if answer.strip() and answer.strip() in pool_gate.PLACEHOLDER_ANSWERS:
            diagnostics["placeholder_exact_answers"] += 1
        if not answer.strip():
            diagnostics["empty_answers"] += 1
        if pool_gate.answer_is_image_only(answer):
            if _IMG_TOKEN_ONLY_RE.match(answer.strip()):
                diagnostics["answer_image_only_exact_tokens"] += 1
            else:
                diagnostics["answer_image_only_with_punct_or_text"] += 1

    return {
        "definition": (
            "pickable=1 AND has_answer=1 AND qscore>=60 "
            "(question_quality 无记录按 60) AND stage IN %s "
            "AND 非 dup AND 非 internal AND 非 manual_block AND 非 active pool_block"
            % (list(stages),)
        ),
        "stages": list(stages),
        "qscore_min": 60,
        "count": count,
        "rule_violations": rule_violations,
        "rule_violation_categories": {
            c: rule_cats.get(c, 0) for c in VIOLATION_CATEGORIES},
        "active_sev2_flags": active_sev2,
        "active_sev1_flags": active_sev1,
        "answer_image_only": named.get("answer_image_only", 0),
        "placeholder_answers": named.get("placeholder_answers", 0),
        "fill_multi_subpart": named.get("fill_multi_subpart", 0),
        "solve_blank_line": named.get("solve_blank_line", 0),
        "choice_multi_letter": named.get("choice_multi_letter", 0),
        "other_defects": other_defects,
        "any_content_defects": any_content,
        "content_problem_kinds": dict(
            sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0]))),
        "diagnostics": dict(sorted(diagnostics.items())),
        "_samples": {k: samples.get(k, []) for k in
                     list(NAMED_POOL_DEFECTS) + ["other_defects"]},
        "_pool_conditions": pool_conds,
    }


def audit_ref_table(conn, table, sample=0):
    """审计一张存 question_ids JSON 的表：缺失 / pickable=0 题号引用。"""
    res = {
        "table": table,
        "exists": False,
        "rows": 0,
        "bad_json_rows": 0,
        "refs_total": 0,
        "refs_missing": 0,
        "refs_pickable_zero": 0,
        "refs_invalid": 0,
        "missing_unique": 0,
        "pickable_zero_unique": 0,
        "invalid_unique": 0,
        "rows_with_invalid": 0,
        "samples": [],
    }
    if not _table_exists(conn, table):
        return res
    res["exists"] = True
    cols = _columns(conn, table)
    if "question_ids" not in cols:
        res["error"] = "missing question_ids column"
        return res
    rows = [dict(r) for r in conn.execute('SELECT * FROM "%s"' % table)]
    res["rows"] = len(rows)

    decoded = []
    all_qids = set()
    for d in rows:
        ids, ok = decode_question_ids(d.get("question_ids"))
        if not ok:
            res["bad_json_rows"] += 1
        decoded.append((d, ids))
        all_qids.update(ids)

    pmap = fetch_pickable_map(conn, all_qids)
    row_id_col = "id" if "id" in cols else None
    missing_refs = pick0_refs = 0
    missing_unique = set()
    pick0_unique = set()
    rows_with_invalid = 0
    samples = []
    for d, ids in decoded:
        row_bad = False
        for qid in ids:
            if qid not in pmap:
                missing_refs += 1
                missing_unique.add(qid)
                row_bad = True
                if sample and len(samples) < sample:
                    samples.append({
                        "row_id": d.get(row_id_col),
                        "qid": qid,
                        "reason": "missing",
                    })
            elif pmap[qid] != 1:
                pick0_refs += 1
                pick0_unique.add(qid)
                row_bad = True
                if sample and len(samples) < sample:
                    samples.append({
                        "row_id": d.get(row_id_col),
                        "qid": qid,
                        "reason": "pickable_zero",
                        "pickable": pmap[qid],
                    })
        if row_bad:
            rows_with_invalid += 1

    res.update({
        "refs_total": sum(len(ids) for _d, ids in decoded),
        "refs_missing": missing_refs,
        "refs_pickable_zero": pick0_refs,
        "refs_invalid": missing_refs + pick0_refs,
        "missing_unique": len(missing_unique),
        "pickable_zero_unique": len(pick0_unique),
        "invalid_unique": len(missing_unique | pick0_unique),
        "rows_with_invalid": rows_with_invalid,
        "samples": samples,
    })
    return res


def audit_make_batches(conn, sample=0):
    """只读计算 make_batches 的批次内题号重复（不重跑随机抽题）。"""
    res = {
        "make_batches_exists": _table_exists(conn, "make_batches"),
        "make_papers_exists": _table_exists(conn, "make_papers"),
        "batches_count": 0,
        "papers_count": 0,
        "refs_total": 0,
        "unique_refs": 0,
        "within_batch_duplicate_occurrences": 0,
        "within_batch_duplicate_pairs": 0,
        "within_batch_duplicate_qids": 0,
        "all_duplicate_occurrences": 0,
        "batches": [],
    }
    if not res["make_papers_exists"]:
        return res

    batch_rows = []
    if res["make_batches_exists"]:
        batch_rows = [dict(r) for r in
                      conn.execute("SELECT * FROM make_batches ORDER BY id")]
    paper_rows = [dict(r) for r in
                  conn.execute("SELECT * FROM make_papers ORDER BY id")]

    ids_by_batch = defaultdict(list)
    papers_count = defaultdict(int)
    all_ids = []
    for p in paper_rows:
        ids = parse_question_ids(p.get("question_ids"))
        bid = p.get("batch_id")
        ids_by_batch[bid].extend(ids)
        papers_count[bid] += 1
        all_ids.extend(ids)

    order = []
    batch_by_id = {}
    for b in batch_rows:
        bid = b.get("id")
        order.append(bid)
        batch_by_id[bid] = b
    for bid in ids_by_batch:
        if bid not in batch_by_id:
            order.append(bid)
            batch_by_id[bid] = {}

    batches = []
    within_occ = within_pairs = within_qids = 0
    for bid in order:
        ids = ids_by_batch.get(bid, [])
        ds = duplicate_summary(ids)
        entry = {
            "batch_id": bid,
            "papers": papers_count.get(bid, 0),
            "refs": ds["refs"],
            "unique_refs": ds["unique_refs"],
            "duplicate_occurrences": ds["duplicate_occurrences"],
            "duplicate_qids": ds["duplicate_qids"],
            "duplicate_pairs": ds["duplicate_pairs"],
            "max_repeat": ds["max_repeat"],
        }
        b = batch_by_id.get(bid) or {}
        for k in ("code", "grade", "term", "subject", "edition", "npapers"):
            if k in b:
                entry[k] = b.get(k)
        if sample:
            c = Counter(ids)
            dups = sorted((qid, n) for qid, n in c.items() if n > 1)
            entry["duplicate_sample"] = [
                {"qid": qid, "count": n} for qid, n in dups[:sample]]
        batches.append(entry)
        within_occ += ds["duplicate_occurrences"]
        within_pairs += ds["duplicate_pairs"]
        within_qids += ds["duplicate_qids"]

    overall = duplicate_summary(all_ids)
    res.update({
        "batches_count": len(batches),
        "papers_count": len(paper_rows),
        "refs_total": overall["refs"],
        "unique_refs": overall["unique_refs"],
        "within_batch_duplicate_occurrences": within_occ,
        "within_batch_duplicate_pairs": within_pairs,
        "within_batch_duplicate_qids": within_qids,
        "all_duplicate_occurrences": overall["duplicate_occurrences"],
        "batches": batches,
    })
    return res


# ---------------------------------------------------------------------------
# 报告组装 / 对比 / 渲染
# ---------------------------------------------------------------------------

def audit_connection(conn, sample=0, db_path=None, db_meta=None):
    """在只读连接上跑完整审计，返回 JSON 可序列化 dict。"""
    t0 = time.time()
    # 代码可能被并行 worker 修改：在扫描前取样指纹，保证与本次加载的模块尽量同版
    code_hashes = {
        "pick_rules_sha256": _file_sha256(os.path.join(ROOT, "pick_rules.py")),
        "pool_gate_sha256": _file_sha256(os.path.join(ROOT, "pool_gate.py")),
    }
    settings = _read_settings(conn)
    stages = pick_rules.parse_stages(settings.get("pool_stages"))
    sample = max(0, int(sample or 0))

    totals = {
        "questions": _count(conn, "questions"),
        "resources": _count(conn, "resources"),
        "pickable_1": 0,
        "pickable_0": 0,
    }
    if _table_exists(conn, "questions"):
        try:
            for r in conn.execute(
                    "SELECT pickable, COUNT(*) c FROM questions GROUP BY pickable"):
                if r["pickable"] == 1:
                    totals["pickable_1"] = r["c"]
                elif r["pickable"] == 0:
                    totals["pickable_0"] = r["c"]
        except sqlite3.Error:
            pass

    viol = audit_pickable_violations(conn, sample=sample)
    pool = audit_eligible_pool(conn, stages, viol.pop("_by_id"), sample=sample)

    stale = {
        "paper_drafts": audit_ref_table(conn, "paper_drafts", sample=sample),
        "exams": audit_ref_table(conn, "exams", sample=sample),
        "make_papers": audit_ref_table(conn, "make_papers", sample=sample),
        "make_batches": audit_make_batches(conn, sample=sample),
    }

    samples = {}
    if sample:
        samples = {
            "pickable_violations": viol.pop("_samples"),
            "eligible_pool_defects": pool.pop("_samples"),
        }
    else:
        viol.pop("_samples", None)
        pool.pop("_samples", None)

    report = {
        "tool": "audit_pool_health",
        "version": TOOL_VERSION,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "meta": {
            "db_path": db_path,
            "db_mtime": (db_meta or {}).get("mtime"),
            "db_size": (db_meta or {}).get("size"),
            "elapsed_seconds": None,
            "pick_rules_sha256": code_hashes["pick_rules_sha256"],
            "pool_gate_sha256": code_hashes["pool_gate_sha256"],
            "settings": {
                "pool_stages_raw": settings.get("pool_stages"),
                "qscore_gate": settings.get("qscore_gate"),
                "noans_out_of_exam": settings.get("noans_out_of_exam"),
            },
        },
        "definitions": {
            "eligible_pool": pool.get("definition"),
            "pool_sql_conditions": pool.pop("_pool_conditions", []),
            "rule_violation_categories": list(VIOLATION_CATEGORIES),
            "content_defects_source": "pool_gate.content_problems",
            "content_defect_categories": {
                "answer_image_only": "答案纯图（pool_gate.answer_is_image_only）",
                "placeholder_answers": "占位答案（pool_gate.answer_is_placeholder）",
                "fill_multi_subpart": "填空题题干含 (1)(2) 多小问",
                "solve_blank_line": "解答题题干含填空线",
                "choice_multi_letter": "选择/多选答案字母异常",
                "other_defects": "其他明显缺陷（页码页脚/分卷标记/答案为空/题型/判断题答案等）",
            },
        },
        "totals": totals,
        "pickable_violations": viol,
        "eligible_pool": pool,
        "stale": stale,
    }
    if samples:
        report["samples"] = samples
    report["meta"]["elapsed_seconds"] = round(time.time() - t0, 1)
    return report


def _get_path(data, path):
    cur = data
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


COMPARE_PATHS = (
    "totals.questions",
    "totals.pickable_1",
    "pickable_violations.total",
    "eligible_pool.count",
    "eligible_pool.rule_violations",
    "eligible_pool.active_sev2_flags",
    "eligible_pool.answer_image_only",
    "eligible_pool.placeholder_answers",
    "eligible_pool.fill_multi_subpart",
    "eligible_pool.solve_blank_line",
    "eligible_pool.choice_multi_letter",
    "eligible_pool.other_defects",
    "eligible_pool.any_content_defects",
    "stale.paper_drafts.refs_missing",
    "stale.paper_drafts.refs_pickable_zero",
    "stale.paper_drafts.refs_invalid",
    "stale.exams.refs_missing",
    "stale.exams.refs_pickable_zero",
    "stale.exams.refs_invalid",
    "stale.make_papers.refs_missing",
    "stale.make_papers.refs_pickable_zero",
    "stale.make_papers.refs_invalid",
    "stale.make_batches.within_batch_duplicate_occurrences",
)


def compare_reports(current, baseline, baseline_path=None):
    metrics = {}
    improved, regressed, unchanged = [], [], []
    for path in COMPARE_PATHS:
        cur = _get_path(current, path)
        old = _get_path(baseline, path)
        if not isinstance(cur, (int, float)) or not isinstance(old, (int, float)):
            continue
        delta = cur - old
        metrics[path] = {"baseline": old, "current": cur, "delta": delta}
        if delta < 0:
            improved.append(path)
        elif delta > 0:
            regressed.append(path)
        else:
            unchanged.append(path)
    return {
        "baseline_path": baseline_path,
        "baseline_generated_at": (baseline or {}).get("generated_at"),
        "metrics": metrics,
        "improved": improved,
        "regressed": regressed,
        "unchanged": unchanged,
    }


def _fmt_delta(old, cur):
    d = cur - old
    if d == 0:
        return "0"
    return "%+d" % d


def render_summary(report):
    """人类可读摘要（Markdown 风格，控制台直接可读）。"""
    lines = []
    meta = report.get("meta") or {}
    totals = report.get("totals") or {}
    viol = report.get("pickable_violations") or {}
    pool = report.get("eligible_pool") or {}
    stale = report.get("stale") or {}
    gate = report.get("gate") or {}

    lines.append("==== 题库组卷池健康审计（只读） ====")
    lines.append("数据库: %s" % meta.get("db_path"))
    lines.append("生成时间: %s | 耗时: %ss | 工具: v%s" % (
        report.get("generated_at"), meta.get("elapsed_seconds"),
        report.get("version")))
    lines.append("规则指纹: pick_rules=%s pool_gate=%s" % (
        (meta.get("pick_rules_sha256") or "?")[:12],
        (meta.get("pool_gate_sha256") or "?")[:12]))
    lines.append("总量: 题目 %s | pickable=1 %s | 资源 %s" % (
        f"{totals.get('questions', 0):,}",
        f"{totals.get('pickable_1', 0):,}",
        f"{totals.get('resources', 0):,}"))
    lines.append("可组卷池口径: %s" % pool.get("definition"))
    lines.append("可组卷池题数: %s" % f"{pool.get('count', 0):,}")
    lines.append("")

    lines.append("[1] pickable=1 但违反现行 pick_rules.cond")
    lines.append("  合计: %s" % f"{viol.get('total', 0):,}")
    for c in VIOLATION_CATEGORIES:
        lines.append("    %-6s: %s" % (
            c, f"{(viol.get('categories') or {}).get(c, 0):,}"))
    lines.append("  其中可组卷池内: %s" % f"{pool.get('rule_violations', 0):,}")
    for c in VIOLATION_CATEGORIES:
        lines.append("    %-6s: %s" % (
            c, f"{(pool.get('rule_violation_categories') or {}).get(c, 0):,}"))
    lines.append("")

    lines.append("[2] 可组卷池内缺陷")
    lines.append("  违反 pick_rules.cond      : %s" % f"{pool.get('rule_violations', 0):,}")
    lines.append("  active sev2 旗标          : %s" % f"{pool.get('active_sev2_flags', 0):,}")
    lines.append("  答案纯图                  : %s" % f"{pool.get('answer_image_only', 0):,}")
    lines.append("  占位答案                  : %s" % f"{pool.get('placeholder_answers', 0):,}")
    lines.append("  填空多小问                : %s" % f"{pool.get('fill_multi_subpart', 0):,}")
    lines.append("  解答题带填空线            : %s" % f"{pool.get('solve_blank_line', 0):,}")
    lines.append("  选择多字母                : %s" % f"{pool.get('choice_multi_letter', 0):,}")
    lines.append("  其他明显缺陷              : %s" % f"{pool.get('other_defects', 0):,}")
    lines.append("  有任何内容缺陷（去重题数）: %s" % f"{pool.get('any_content_defects', 0):,}")
    diag = pool.get("diagnostics") or {}
    if diag:
        lines.append("  诊断口径: " + " | ".join(
            "%s=%s" % (k, f"{v:,}") for k, v in diag.items()))
    kinds = pool.get("content_problem_kinds") or {}
    if kinds:
        lines.append("  缺陷明细: " + "；".join(
            "%s=%s" % (k, f"{v:,}") for k, v in list(kinds.items())[:15]))
    lines.append("")

    lines.append("[3] 卡密组卷 / 智能组卷失效题号")
    for key, label in (("paper_drafts", "paper_drafts"),
                       ("exams", "exams"),
                       ("make_papers", "make_papers")):
        t = stale.get(key) or {}
        lines.append(
            "  %-12s: 记录 %s | 题号引用 %s | 缺失 %s | pickable=0 %s | 失效合计 %s"
            "（唯一 %s）| 含失效记录 %s" % (
                label, f"{t.get('rows', 0):,}", f"{t.get('refs_total', 0):,}",
                f"{t.get('refs_missing', 0):,}", f"{t.get('refs_pickable_zero', 0):,}",
                f"{t.get('refs_invalid', 0):,}", f"{t.get('invalid_unique', 0):,}",
                f"{t.get('rows_with_invalid', 0):,}"))
    mb = stale.get("make_batches") or {}
    lines.append(
        "  make_batches: %s 批 %s 卷 | 引用 %s（唯一 %s）| 批次内重复 %s 次"
        "（重复题号 %s，成对 %s）| 全局重复 %s 次" % (
            f"{mb.get('batches_count', 0):,}", f"{mb.get('papers_count', 0):,}",
            f"{mb.get('refs_total', 0):,}", f"{mb.get('unique_refs', 0):,}",
            f"{mb.get('within_batch_duplicate_occurrences', 0):,}",
            f"{mb.get('within_batch_duplicate_qids', 0):,}",
            f"{mb.get('within_batch_duplicate_pairs', 0):,}",
            f"{mb.get('all_duplicate_occurrences', 0):,}"))
    for b in mb.get("batches") or []:
        lines.append(
            "    batch %s: %s 卷 / 引用 %s / 唯一 %s / 重复 %s 次" % (
                b.get("batch_id"), b.get("papers"), b.get("refs"),
                b.get("unique_refs"), b.get("duplicate_occurrences")))
    lines.append("")

    samples = report.get("samples")
    if samples:
        lines.append("[4] 样例")
        v_s = samples.get("pickable_violations") or {}
        for c in VIOLATION_CATEGORIES:
            items = v_s.get(c) or []
            if items:
                lines.append("  违规[%s]: %s" % (c, ", ".join(
                    "#%s(%s,%s)" % (x.get("id"), x.get("qtype"), x.get("detail"))
                    for x in items)))
        p_s = samples.get("eligible_pool_defects") or {}
        for c in list(NAMED_POOL_DEFECTS) + ["other_defects"]:
            items = p_s.get(c) or []
            if items:
                lines.append("  池缺陷[%s]: %s" % (
                    NAMED_POOL_LABELS.get(c, c),
                    ", ".join("#%s(%s:%s)" % (
                        x.get("id"), x.get("qtype"),
                        (x.get("detail") or "")[:24]) for x in items)))
        lines.append("")

    if gate:
        lines.append("[5] 验收闸门（--fail-on-defects）")
        if gate.get("has_defects"):
            lines.append("  未通过，仍有缺陷项 %s 项:" % len(gate.get("failing") or []))
            for name, val in (gate.get("metrics") or {}).items():
                if val:
                    lines.append("    %-42s %s" % (name, f"{val:,}"))
        else:
            lines.append("  通过：所有验收缺陷指标均为 0")
        if gate.get("has_defects") and not gate.get("fail_on_defects"):
            lines.append("  未启用 --fail-on-defects，本次退出码 0（启用时为 1）")
        else:
            lines.append("  退出码: %s" % gate.get("exit_code"))
        lines.append("")

    cmp_ = report.get("compare")
    if cmp_:
        lines.append("[6] 与基线对比: %s（基线时间 %s）" % (
            cmp_.get("baseline_path"), cmp_.get("baseline_generated_at")))
        for path, v in (cmp_.get("metrics") or {}).items():
            if v["delta"] != 0:
                lines.append("  %-48s %s -> %s (%s)" % (
                    path, f"{v['baseline']:,}", f"{v['current']:,}",
                    _fmt_delta(v["baseline"], v["current"])))
        lines.append("  改善 %s 项 / 回退 %s 项 / 不变 %s 项" % (
            len(cmp_.get("improved") or []), len(cmp_.get("regressed") or []),
            len(cmp_.get("unchanged") or [])))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _db_meta(db_path):
    try:
        st = os.stat(db_path)
        return {
            "mtime": datetime.fromtimestamp(st.st_mtime).strftime(
                "%Y-%m-%d %H:%M:%S"),
            "size": st.st_size,
        }
    except OSError:
        return {}


def run_audit(db_path=None, sample=0):
    """打开只读库并跑审计；整个读取在单个只读事务里拿一致快照。"""
    db_path = os.path.abspath(db_path or DEFAULT_DB)
    meta = _db_meta(db_path)
    conn = connect_ro(db_path)
    try:
        conn.execute("BEGIN")
        report = audit_connection(
            conn, sample=sample, db_path=db_path, db_meta=meta)
    finally:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        conn.close()
    return report


def _write_text(path, text):
    d = os.path.dirname(os.path.abspath(path))
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(
        description="题库组卷池健康只读审计（不改 data/app.db）")
    ap.add_argument("--db", default=None,
                    help="数据库路径，默认 data/app.db（只读打开）")
    ap.add_argument("--json", action="store_true",
                    help="stdout 输出 JSON（默认输出人类可读摘要）")
    ap.add_argument("--out", default=None,
                    help="报告写出路径：.json 写 JSON，.md/.markdown 写 Markdown 摘要")
    ap.add_argument("--sample", type=int, default=0,
                    help="每类缺陷输出最多 N 条典型题目样例（默认 0）")
    ap.add_argument("--fail-on-defects", action="store_true",
                    help="有任何验收缺陷指标 >0 时退出码为 1")
    ap.add_argument("--compare", default=None,
                    help="与基线 JSON 报告对比（只读）")
    args = ap.parse_args(argv)

    report = run_audit(args.db, sample=args.sample)

    if args.compare:
        with open(args.compare, "r", encoding="utf-8") as f:
            baseline = json.load(f)
        report["compare"] = compare_reports(
            report, baseline, baseline_path=os.path.abspath(args.compare))

    report["gate"] = build_gate(report, fail_on_defects=args.fail_on_defects)

    json_text = json.dumps(report, ensure_ascii=False, indent=2)
    summary_text = render_summary(report)

    if args.out:
        if args.out.lower().endswith((".md", ".markdown")):
            _write_text(args.out, summary_text)
        else:
            _write_text(args.out, json_text + "\n")

    if args.json:
        print(json_text)
    else:
        print(summary_text, end="")

    return report["gate"]["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
