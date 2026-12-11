# -*- coding: utf-8 -*-
"""
可选的自定义驱动

当 JSON 步骤表达不了复杂逻辑时（循环、条件、取数据），在这里用 Python 实现。
框架会优先调用 run()；返回 None 或不存在 run 时回落到 spec.json 的 steps。

约定:
    run(capability: str, params: dict, plugin) -> dict
    dict 至少包含 success 字段。

示例:
def run(capability, params, plugin):
    if capability != "export_all":
        return None
    # 用 plugin 的窗口规则拿到窗口，再直接调 backend
    from appctl import UIABackend
    return {"success": True, "result": "done"}
"""


def run(capability, params, plugin):
    return None
