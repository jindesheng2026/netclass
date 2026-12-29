# -*- coding: utf-8 -*-
"""解析引擎指纹（D400）

为什么需要它：库里的题不是一次性解析出来的，而是几十代 parser/textkit 反复
迭代的产物，中间还叠了几十个批量清洗脚本。库里没有任何字段记录「这道题是
哪个版本的引擎抽出来的」，于是「引擎早就修好了、库里还是旧的」这件事只能
靠老师人肉报题发现——报一次修一条，痛点永远在别处再冒。

做法：把决定「同一份原卷会被抽成什么样」的模块内容做 sha1，取前 12 位作为
version。

- 每次解析入库，把 version 写进 resources.parser_ver
- parser_ver 与当前 version 不同的卷就是 stale（待重解析）
- parser_ver 为 NULL 的卷是历史卷（从未记录过版本），一律按 stale 处理

注意：这里只记录「解析链路」的版本。后处理清洗脚本（qc_fix / 各类 _apply.py）
改了库内字段但没改引擎时，parser_ver 不会变——这类改动必须自己留台账，
不能指望指纹发现。
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# 决定抽取/切题结果的模块；改动其中任何一个都必须让 version 变
MODULES = (
    'textkit.py',       # 抽取层：docx / doc / pdf → 行
    'parser.py',        # 切题层：行 → 题干 / 选项 / 答案 / 解析
    'qclean.py',        # 题面清洗
    'stemjunk.py',      # 题干页脚剥离
    'knowledge.py',     # 考点
    'dedupe.py',        # 卷内去重
    'answer_carry.py',  # 重解析保护：历史答案回填
    'ans_parse.py',
    'ans_split.py',
    'ans_guard.py',     # 答案错配守卫（D405）
    'normalize.py',
    'qmath.py',
    'formula_gate.py',
    'qc_rules.py',      # 入库闸门
    'ingest.py',
)

_cache = {}


def fingerprint():
    """当前引擎指纹：12 位十六进制。模块缺失时用占位内容参与计算，不抛异常。"""
    if 'v' in _cache:
        return _cache['v']
    h = hashlib.sha1()
    for fn in MODULES:
        h.update(fn.encode('utf-8'))
        try:
            with open(os.path.join(HERE, fn), 'rb') as f:
                h.update(f.read())
        except Exception:
            h.update(b'-missing-')
    v = h.hexdigest()[:12]
    _cache['v'] = v
    return v


def detail():
    """每个模块的 8 位指纹：version 变了以后，用它定位是哪个文件改动造成的。"""
    out = []
    for fn in MODULES:
        try:
            with open(os.path.join(HERE, fn), 'rb') as f:
                out.append((fn, hashlib.sha1(f.read()).hexdigest()[:8]))
        except Exception:
            out.append((fn, 'missing'))
    return out


def stamp(conn, rid, ver=None):
    """把版本写进 resources.parser_ver。失败不影响入库主流程。"""
    v = ver or fingerprint()
    try:
        conn.execute('UPDATE resources SET parser_ver=? WHERE id=?', (v, rid))
    except Exception:
        pass
    return v


def is_stale(ver):
    """卷是否待重解析：NULL / 空 / 与当前指纹不同，都算 stale。"""
    return (ver or '') != fingerprint()


if __name__ == '__main__':
    print('当前引擎指纹：', fingerprint())
    for fn, h in detail():
        print('  %-18s %s' % (fn, h))
