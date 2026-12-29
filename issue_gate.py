# -*- coding: utf-8 -*-
r"""issue_gate.py —— 旧入口，语义级判据已并入 qa.py。

这一层当初是「把病害台账的判据接进入库闸」，现在注册表（issue_registry）自己就能说清
「跑哪些、什么严重度、哪几科才跑」，所以判据、写库、出池都在 qa.py 里。

留这个文件同样只为两个原因：ingest.py 的调用点不改；回滚只换实现。

新代码请直接 `import qa`。
"""
import sys
import os

import qa

ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(ROOT, "tools")
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import issue_scan as IS  # noqa: E402

MEDIA = os.path.join(ROOT, "data", "media")

# 旧名字照旧能用（有别的脚本按名字 import 过）
r06_suspect = qa.r06_suspect
r13_footer = qa.r13_footer
r01_frag = qa.r01_frag
r09_stem_onlyopt = IS.py_r09_stem_onlyopt

# 兼容旧形状：code, 函数, 中文名
CHECKS = (
    ("R01", qa.r01_frag, "公式角标压成孤立数字行"),
    ("R02", IS.py_r02_hold, "答案混入解析"),
    ("R04", IS.py_ana_dup, "解析句级重复"),
    ("R05", IS.py_notice_line, "题干混入答题卡说明"),
    ("R07", IS.py_r07_tail, "选择题丢选项（尾部括号）"),
    ("R09", IS.py_r09_stem_onlyopt, "题干只剩选项、原题干丢失"),
    ("R13", qa.r13_footer, "页脚冒充题"),
)
SUBJ_R01_OK = qa.re.compile(u"数学|物理|化学|科学")


def apply(conn, rid, source="gate"):
    """对刚入库的一卷逐题判。返回 (block 题数, 修复题数)。

    旧实现自己写 quality_flags、自己清 pickable；现在都走 qa：
      audit（纯判）→ save（落库 + block 出池）→ repair（R07 补选项这类改写）
    """
    findings = qa.audit(conn, rid)
    if not findings:
        return 0, 0
    qa.save(conn, findings, source=source)
    fixed = qa.repair(conn, findings)
    block = sum(1 for f in findings if f["sev"] == 1)
    return block, fixed


if __name__ == "__main__":
    import sqlite3
    conn = sqlite3.connect(qa.DB, timeout=120)
    rid = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    print(apply(conn, rid, source="manual"))
    conn.commit()