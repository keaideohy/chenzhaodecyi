# -*- coding: utf-8 -*-
"""
说明书探针

扫描一个窗口的控件树，把每个可交互控件翻译成说明书条目（status=draft）。
这是"AI 自己写说明书"的第一步：先拿到结构化事实，再交给 AI 补功能描述，
最后必须人工审核才会变成 approved。
"""
import re
from typing import Any, Dict, List, Optional

from . import spec as spec_mod

TYPE_CN = {
    "button": "按钮",
    "splitbutton": "下拉按钮",
    "edit": "输入框",
    "document": "文档区",
    "text": "文本",
    "menuitem": "菜单项",
    "menu": "菜单",
    "menubar": "菜单栏",
    "combobox": "下拉框",
    "checkbox": "复选框",
    "radiobutton": "单选框",
    "tabitem": "标签页",
    "tab": "标签栏",
    "listitem": "列表项",
    "list": "列表",
    "treeitem": "树节点",
    "tree": "树",
    "hyperlink": "链接",
    "slider": "滑块",
    "spinner": "数字框",
    "toolbar": "工具栏",
    "window": "窗口",
    "pane": "面板",
    "group": "分组",
    "scrollbar": "滚动条",
    "statusbar": "状态栏",
}

ACTION_CN = {
    "click": "点击",
    "set_value": "写入内容",
    "get_value": "读取内容",
    "toggle": "切换开关",
    "select": "选中",
    "expand": "展开",
}


def slug(text: str, fallback: str = "cap") -> str:
    text = re.sub(r"[\\/:*?\"<>|\s]+", "_", (text or "").strip())
    text = re.sub(r"_+", "_", text).strip("_")
    return (text or fallback)[:32]


class SpecProbe:
    """把窗口控件树转成说明书草稿"""

    def __init__(self, backend):
        self.backend = backend

    # ---------- 单个控件 -> 能力 ----------

    @staticmethod
    def _action_for(item: Dict[str, Any]) -> str:
        patterns = item.get("patterns") or {}
        ctype = (item.get("control_type") or "").lower().replace("control", "")
        if patterns.get("value") and ctype in ("edit", "document", "text"):
            return "set_value"
        if patterns.get("toggle"):
            return "toggle"
        if patterns.get("selection"):
            return "select"
        if ctype in ("combobox", "menu", "menuitem", "splitbutton") and patterns.get("expand"):
            return "expand"
        return "click"

    @staticmethod
    def _path_text(item: Dict[str, Any]) -> str:
        parts = []
        for step in item.get("path") or []:
            label = step.get("name") or step.get("automation_id") or step.get("control_type", "")
            if label:
                parts.append(str(label))
        return " > ".join(parts) if parts else "窗口根节点"

    @staticmethod
    def _step_for(action: str, selector: Dict[str, Any]) -> Dict[str, Any]:
        step: Dict[str, Any] = {"action": action, "selector": selector}
        if action == "set_value":
            # 写入动作必须把参数映射进步骤，否则会写入空字符串
            step["params"] = {"value": "{{text}}"}
        elif action in ("type", "send_keys"):
            step["params"] = {"text": "{{text}}"}
        return step

    def _capability_for(self, item: Dict[str, Any]) -> Dict[str, Any]:
        ctype = (item.get("control_type") or "").lower().replace("control", "")
        type_cn = TYPE_CN.get(ctype, ctype or "控件")
        name = " ".join((item.get("name") or "").split())[:40]
        action = self._action_for(item)
        selector = dict(item.get("selector") or {})
        if item.get("path"):
            selector["path"] = item["path"]

        params: Dict[str, Any] = {}
        if action == "set_value":
            params["text"] = {"type": "string", "required": True,
                              "description": "要写入的内容"}
        if action == "get_value":
            params["_none"] = {"type": "null", "required": False, "description": "无参数"}

        rect = item.get("rect") or {}
        where = self._path_text(item)
        description = f"{type_cn}"
        if name:
            description += f"「{name}」"
        description += f"，位于 {where}；控制方式：{ACTION_CN.get(action, action)}。"
        description += "（功能说明待补充）"

        cap: Dict[str, Any] = {
            "title": f"{type_cn}{('「' + name + '」') if name else ''}",
            "description": description,
            "status": "draft",
            "keywords": [name, type_cn, ctype] if name else [type_cn, ctype],
            "params": params,
            "steps": [self._step_for(action, selector)],
        }
        if rect:
            cap["hint"] = f"区域 {rect.get('width')}x{rect.get('height')}"
        return cap

    @staticmethod
    def _cap_name(item: Dict[str, Any], used: Dict[str, Any]) -> str:
        ctype = (item.get("control_type") or "control").lower().replace("control", "")
        label = item.get("name") or item.get("automation_id") or ""
        base = f"{ctype}_{slug(label, 'item')}"
        name = base
        i = 2
        while name in used:
            name = f"{base}_{i}"
            i += 1
        return name

    # ---------- 窗口/进程 -> 说明书 ----------

    def probe_window(self, win, only_interactive: bool = True, max_items: int = 400) -> Dict[str, Any]:
        items = self.backend.snapshot(win, only_interactive=only_interactive)
        capabilities: Dict[str, Any] = {}
        for item in items:
            if len(capabilities) >= max_items:
                break
            ctype = (item.get("control_type") or "").lower().replace("control", "")
            # 无名称且无 AutomationId 的控件无法被人读懂，也无法稳定定位，跳过
            if not (item.get("name") or item.get("automation_id")):
                continue
            if ctype not in ("edit", "document") and len(item.get("name") or "") > 60:
                continue
            name = self._cap_name(item, capabilities)
            capabilities[name] = self._capability_for(item)
        return capabilities

    def build_spec(self, app_id: str, app_name: str, win, window_rule: Dict[str, Any],
                   only_interactive: bool = True, max_items: int = 400) -> Dict[str, Any]:
        spec = spec_mod.new_spec(app_id, app_name)
        spec["window"] = window_rule
        spec["status"] = "draft"
        spec["mode"] = "incremental"
        spec["updated_by"] = "ai"
        spec["notes"] = (
            f"由探针自动生成：扫描到 {max_items} 个以内可交互控件，"
            "功能描述需 AI 优化并由人工审核后方可执行。"
        )
        spec["capabilities"] = self.probe_window(win, only_interactive, max_items)
        return spec

    def merge_capabilities(self, existing: Dict[str, Any], new_caps: Dict[str, Any]) -> Dict[str, Any]:
        """把新扫描到的控件并入已有说明书：不覆盖已核准的能力"""
        result = dict(existing or {})
        for name, cap in (new_caps or {}).items():
            if name in result:
                continue
            result[name] = cap
        return result
