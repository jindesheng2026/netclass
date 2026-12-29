# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
p = r"E:\jin\netclass\题库检测规则.MD"
add = """
**补测**：`摩擦力+物理+八年级` 2,734 道；`摩擦力+物理+九年级+实验` 537 道；`%` 和 `_` 按字面量匹配（`100%` 命中 724 道、`x%` 43 道，没有退化成 LIKE 通配）；题库页 `teacher.html` 顶部也加了快捷搜索框，直接跳 `/search`。

**顺带发现（未处理）**：跨科错配以小比例存在——「摩擦力」5,001 道里数学 20、化学 6、生物 4、语文 1，「欧姆定律」753 道里数学 8（如《数学（河北卷）.pdf》里其实是理科综合电学题）。属题库分类问题，不在搜题功能范围，待单独立项扫描。
"""
s = io.open(p, encoding="utf-8").read()
io.open(p, "w", encoding="utf-8").write(s.rstrip() + add)
print("lines", len(io.open(p, encoding="utf-8").read().splitlines()))
