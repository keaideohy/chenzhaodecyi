# -*- coding: utf-8 -*-
"""
appctl - 应用底层控制层（后门模式）

核心思路：不截图、不 OCR、不猜坐标，直接用 Windows UI Automation
拿到控件句柄去操作。每个软件一份"AI 控制说明书"（插件目录里的 spec.json），
说明书由 AI 生成/优化，人工审核后才允许执行。

对外入口:
    from appctl import get_hub
    hub = get_hub()
    hub.handle("list")
    hub.handle("run notepad write_text {\"text\": \"你好\"}")
"""
from typing import Optional

from .backend_adb import AdbBackend, AdbError
from .backend_uia import UIABackend, UIAError, UIA_OK
from .backend_win32 import Win32Backend
from .plugin import AppPlugin
from .registry import AppRegistry
from .runtime import AppRuntime, AppControlHub, BUILTIN_CAPABILITIES
from .probe import SpecProbe
from .optimizer import SpecOptimizer

_hub: Optional[AppControlHub] = None


def get_hub() -> AppControlHub:
    """全局单例（CLI 与 Agent 共用同一份插件/说明书）"""
    global _hub
    if _hub is None:
        _hub = AppControlHub()
    return _hub


__all__ = [
    "UIABackend", "UIAError", "UIA_OK", "Win32Backend", "AdbBackend", "AdbError",
    "AppPlugin", "AppRegistry", "AppRuntime", "AppControlHub",
    "BUILTIN_CAPABILITIES", "SpecProbe", "SpecOptimizer", "get_hub",
]
