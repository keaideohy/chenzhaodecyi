# -*- coding: utf-8 -*-
"""
UIA 底层驱动

直接通过 Windows UI Automation 访问控件树：
- 不截图、不做 OCR、不靠坐标猜
- 按 AutomationId / ClassName / ControlType / Name 精确定位控件
- 通过 Invoke / Value / Toggle / SelectionItem 等 Pattern 触发行为

这一层是"后门"的地基：AI 拿到的是控件句柄，不是像素。
"""
import re
import threading
import time
from typing import Any, Dict, Iterator, List, Optional

try:
    import uiautomation as auto
    UIA_OK = True
    UIA_IMPORT_ERROR = ""
except Exception as e:  # pragma: no cover
    auto = None
    UIA_OK = False
    UIA_IMPORT_ERROR = str(e)

# UIA 的控件/Pattern 只能在本线程创建和使用；新线程（例如界面的后台执行线程）
# 必须先初始化 COM，否则会报「尚未调用 CoInitialize」
_thread_state = threading.local()


def ensure_uia_thread() -> None:
    """确保当前线程初始化过 UIAutomation"""
    if auto is None or getattr(_thread_state, "ready", False):
        return
    auto.InitializeUIAutomationInCurrentThread()
    _thread_state.ready = True


class UIAError(RuntimeError):
    """底层驱动错误"""


def _call(fn, default=None):
    """安全调用 UIA 属性（控件随时可能消失）"""
    try:
        return fn()
    except Exception:
        return default


def normalize(value) -> str:
    return " ".join(str(value or "").split()).lower()


def _ctrl_type(value: str) -> str:
    return normalize(value).replace("control", "")


def _rect_of(control) -> Optional[Dict[str, int]]:
    rect = _call(lambda: control.BoundingRectangle)
    if not rect:
        return None
    width = _call(lambda: rect.right - rect.left, 0) or 0
    height = _call(lambda: rect.bottom - rect.top, 0) or 0
    return {
        "left": _call(lambda: rect.left, 0),
        "top": _call(lambda: rect.top, 0),
        "width": width,
        "height": height,
    }


class UIABackend:
    """UIA 后端：窗口管理 + 控件定位 + 动作执行"""

    # 产生"动作"的控件类型，probe 时优先收录
    # 只保留真正能被点击/输入的叶子控件；menu/toolbar/tab/list/tree 等容器不收录
    INTERACTIVE_TYPES = {
        "button", "menuitem", "edit", "combobox", "checkbox", "radiobutton",
        "tabitem", "listitem", "treeitem", "hyperlink", "splitbutton", "slider",
        "spinner", "document",
    }

    def __init__(self, default_timeout: float = 2.0, max_depth: int = 12):
        if not UIA_OK:
            raise UIAError(f"uiautomation 不可用: {UIA_IMPORT_ERROR}")
        self.default_timeout = default_timeout
        self.max_depth = max_depth
        self._pid_names: Optional[Dict[int, str]] = None
        self._pid_names_at = 0.0

    # ================= 窗口 =================

    PID_CACHE_TTL = 2.0

    def _exe_name(self, pid: int) -> str:
        if not pid:
            return ""
        if self._pid_names is None or time.time() - self._pid_names_at > self.PID_CACHE_TTL:
            self._refresh_pid_names()
        return self._pid_names.get(pid, "")

    def _refresh_pid_names(self) -> None:
        """重建 pid -> exe 映射；带短 TTL，新启动的软件才能立刻按 exe 匹配到窗口"""
        mapping: Dict[int, str] = {}
        try:
            for proc in auto.GetProcesses() or []:
                name = _call(lambda: proc.exeName, "") or ""
                if name:
                    mapping[proc.pid] = name
        except Exception:
            pass
        self._pid_names = mapping
        self._pid_names_at = time.time()

    @staticmethod
    def _patterns(control) -> Dict[str, bool]:
        """探测控件支持哪些 UIA Pattern（决定用哪种动作控制它）"""
        result = {}
        for key, getter in (
            ("value", "GetValuePattern"),
            ("invoke", "GetInvokePattern"),
            ("toggle", "GetTogglePattern"),
            ("selection", "GetSelectionItemPattern"),
            ("expand", "GetExpandCollapsePattern"),
            ("window", "GetWindowPattern"),
        ):
            try:
                ok = getattr(control, getter)() is not None
            except Exception:
                ok = False
            result[key] = ok
        return result

    def describe(self, control, with_exe: bool = False) -> Dict[str, Any]:
        """控件快照（用于 probe / 调试 / 结果返回）

        with_exe 默认关闭：枚举进程很慢，只有创建插件/列窗口时才需要。
        """
        pid = _call(lambda: control.ProcessId, 0) or 0
        return {
            "name": _call(lambda: control.Name, "") or "",
            "control_type": _call(lambda: control.ControlTypeName, "") or "",
            "automation_id": _call(lambda: control.AutomationId, "") or "",
            "class_name": _call(lambda: control.ClassName, "") or "",
            "process_id": pid,
            "exe": self._exe_name(pid) if with_exe else "",
            "enabled": bool(_call(lambda: control.IsEnabled, False)),
            "offscreen": bool(_call(lambda: control.IsOffscreen, True)),
            "rect": _rect_of(control),
            "patterns": self._patterns(control),
        }

    def list_windows(self) -> List[Dict[str, Any]]:
        """枚举当前所有可见顶层窗口"""
        ensure_uia_thread()
        root = auto.GetRootControl()
        windows = []
        for win in _call(lambda: root.GetChildren(), []) or []:
            info = self.describe(win, with_exe=True)
            rect = info.get("rect") or {}
            if not info["name"]:
                continue
            if rect.get("width", 0) <= 0 or rect.get("height", 0) <= 0:
                continue
            windows.append(info)
        return windows

    def _window_brief(self, control, need_exe: bool = False) -> Dict[str, Any]:
        """窗口匹配用的轻量信息（不探测 Pattern，尽量少走 COM）"""
        pid = _call(lambda: control.ProcessId, 0) or 0
        return {
            "name": _call(lambda: control.Name, "") or "",
            "class_name": _call(lambda: control.ClassName, "") or "",
            "process_id": pid,
            "exe": self._exe_name(pid) if need_exe else "",
        }

    def _match_window(self, info: Dict[str, Any], spec: Dict[str, Any]) -> bool:
        title_regex = spec.get("title_regex")
        if title_regex and not re.search(title_regex, info.get("name", ""), re.I):
            return False
        title = spec.get("title")
        if title and normalize(title) not in normalize(info.get("name", "")):
            return False
        class_name = spec.get("class_name")
        if class_name and normalize(class_name) != normalize(info.get("class_name")):
            return False
        exe = spec.get("exe")
        if exe and normalize(exe) != normalize(info.get("exe")):
            return False
        process_id = spec.get("process_id")
        if process_id and int(process_id) != info.get("process_id"):
            return False
        return bool(spec)

    def _enumerate_window(self, spec: Dict[str, Any]):
        """枚举桌面顶层窗口逐个匹配（兜底，速度较慢）"""
        root = auto.GetRootControl()
        need_exe = bool(spec.get("exe"))
        for win in _call(lambda: root.GetChildren(), []) or []:
            if self._match_window(self._window_brief(win, need_exe), spec):
                return win
        return None

    def _native_window(self, spec: Dict[str, Any]):
        """用 UIA 原生 FindFirst 直接查窗口（快 5-10 倍）"""
        if spec.get("exe") or spec.get("process_id"):
            return None  # 这两种条件原生接口不便表达，走枚举
        props: Dict[str, Any] = {}
        if spec.get("class_name"):
            props["ClassName"] = spec["class_name"]
        if spec.get("title_regex"):
            props["RegexName"] = spec["title_regex"]
        elif spec.get("title"):
            props["SubName"] = spec["title"]
        if not props:
            return None
        try:
            root = auto.GetRootControl()
            control = root.Control(searchDepth=2, **props)
            if control is not None and control.Exists(0):
                if self._match_window(self._window_brief(control), spec):
                    return control
        except Exception:
            return None
        return None

    def find_window(self, spec: Dict[str, Any], timeout: Optional[float] = None) -> Optional[Any]:
        """按窗口特征查找窗口对象，找不到返回 None"""
        if not spec:
            return None
        ensure_uia_thread()
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            win = self._native_window(spec) or self._enumerate_window(spec)
            if win is not None:
                return win
            if time.time() >= deadline:
                return None
            time.sleep(0.2)

    def require_window(self, spec: Dict[str, Any], timeout: Optional[float] = None) -> Any:
        win = self.find_window(spec, timeout)
        if win is None:
            raise UIAError(f"窗口未找到: {spec}")
        return win

    def window_action(self, win, action: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """窗口级动作：activate/minimize/maximize/restore/close

        close 时有未保存内容会弹保存对话框，默认自动选「不保存」；
        传 params={"keep_prompt": True} 可保留对话框交给人工处理。
        """
        params = params or {}
        ensure_uia_thread()
        try:
            if action in ("activate", "focus"):
                _call(lambda: win.SetActive())
                _call(lambda: win.SetFocus())
            elif action == "minimize":
                _call(lambda: win.GetWindowPattern().SetWindowVisualState(auto.WindowVisualState.Minimized))
            elif action == "maximize":
                _call(lambda: win.GetWindowPattern().SetWindowVisualState(auto.WindowVisualState.Maximized))
            elif action == "restore":
                _call(lambda: win.GetWindowPattern().SetWindowVisualState(auto.WindowVisualState.Normal))
            elif action == "close":
                pid = _call(lambda: win.ProcessId, 0)
                hwnd = _call(lambda: win.NativeWindowHandle, 0)
                name = self.describe(win).get("name", "")
                _call(lambda: win.GetWindowPattern().Close())
                method = "window_pattern"
                # WinUI 应用（新版记事本等）对 WindowPattern.Close 无反应，退回 WM_CLOSE
                if hwnd and self._window_alive(hwnd, 0.4):
                    method = self._post_close(hwnd)
                dismissed = ""
                if not params.get("keep_prompt"):
                    dismissed = self._dismiss_save_prompt(pid)
                time.sleep(0.15)
                result = {"success": True, "action": action, "window": name,
                          "method": method}
                if dismissed:
                    result["dismissed_prompt"] = dismissed
                    result["note"] = f"有未保存内容，已自动选择「{dismissed}」"
                return result
            else:
                return {"success": False, "error": f"未知窗口动作: {action}"}
            time.sleep(0.15)
            return {"success": True, "action": action, "window": self.describe(win)["name"]}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ---------- 保存提示处理 ----------

    @staticmethod
    def _window_alive(hwnd: int, timeout: float = 0.4) -> bool:
        """等一下再判断窗口句柄是否还存在"""
        try:
            import win32gui
        except Exception:
            time.sleep(timeout)
            return False
        deadline = time.time() + timeout
        while time.time() < deadline:
            if not win32gui.IsWindow(hwnd):
                return False
            time.sleep(0.1)
        return win32gui.IsWindow(hwnd)

    @staticmethod
    def _post_close(hwnd: int) -> str:
        """给窗口发 WM_CLOSE（WinUI 应用只认这个）"""
        try:
            import win32con
            import win32gui
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.4)
            return "wm_close"
        except Exception:
            return "failed"

    @staticmethod
    def _is_no_save_button(name: str) -> bool:
        text = normalize(name).lower()
        if not text:
            return False
        if "不保存" in text or "不儲存" in text or "don't save" in text or "dont save" in text:
            return True
        return text in ("否", "no", "&no")

    def _dismiss_save_prompt(self, pid: int, timeout: float = 2.5) -> str:
        """关闭窗口后若出现「是否保存」对话框，自动点「不保存」

        返回被点击的按钮名；没有弹框则返回空字符串。
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            time.sleep(0.2)
            dialog = self._find_save_dialog(pid)
            if dialog is None:
                continue
            for btn in self._descendant_buttons(dialog):
                name = _call(lambda b=btn: b.Name, "")
                if self._is_no_save_button(name):
                    _call(lambda b=btn: b.GetInvokePattern().Invoke())
                    time.sleep(0.3)
                    return name
        return ""

    def _find_save_dialog(self, pid: int):
        """在同进程的顶层窗口里找带「不保存」按钮的对话框"""
        for win in self._children(auto.GetRootControl()):
            try:
                if not _call(lambda: win.ControlTypeName, "").endswith("WindowControl"):
                    continue
                if pid and _call(lambda: win.ProcessId, 0) != pid:
                    continue
            except Exception:
                continue
            for btn in self._descendant_buttons(win):
                if self._is_no_save_button(_call(lambda b=btn: b.Name, "")):
                    return win
        return None

    def _descendant_buttons(self, control) -> List[Any]:
        buttons: List[Any] = []
        stack = [control]
        while stack:
            node = stack.pop()
            for child in self._children(node):
                if _call(lambda c=child: c.ControlTypeName, "") == "ButtonControl":
                    buttons.append(child)
                stack.append(child)
        return buttons

    # ================= 控件定位 =================

    @staticmethod
    def _children(control) -> List[Any]:
        return _call(lambda: control.GetChildren(), []) or []

    def _match(self, control, selector: Dict[str, Any]) -> bool:
        """按选择器匹配单个控件"""
        automation_id = selector.get("automation_id")
        if automation_id and normalize(_call(lambda: control.AutomationId, "")) != normalize(automation_id):
            return False
        class_name = selector.get("class_name")
        if class_name and normalize(_call(lambda: control.ClassName, "")) != normalize(class_name):
            return False
        control_type = selector.get("control_type")
        if control_type and _ctrl_type(_call(lambda: control.ControlTypeName, "")) != _ctrl_type(control_type):
            return False
        name_regex = selector.get("name_regex")
        if name_regex:
            if not re.search(name_regex, _call(lambda: control.Name, "") or "", re.I):
                return False
        else:
            name = selector.get("name")
            if name and normalize(_call(lambda: control.Name, "")) != normalize(name):
                return False
        if not any(selector.get(k) for k in ("automation_id", "class_name", "control_type", "name", "name_regex")):
            return False
        return True

    def _first_child_match(self, parent, selector: Dict[str, Any], index: int = 0) -> Optional[Any]:
        hits = [c for c in self._children(parent) if self._match(c, selector)]
        if not hits:
            return None
        return hits[index] if 0 <= index < len(hits) else hits[-1]

    def _dfs_match(self, root, selector: Dict[str, Any], index: int = 0) -> Optional[Any]:
        """深度优先直搜（无 path 提示时的兜底）"""
        hits: List[Any] = []
        stack = [(root, 0)]
        visited = 0
        while stack and visited < 4000:
            control, depth = stack.pop()
            visited += 1
            if self._match(control, selector):
                hits.append(control)
                if len(hits) > index:
                    return hits[index]
            if depth >= self.max_depth:
                continue
            for child in reversed(self._children(control)):
                stack.append((child, depth + 1))
        return hits[index] if 0 <= index < len(hits) else None

    def locate(self, win, selector: Dict[str, Any]) -> Optional[Any]:
        """定位控件：有 path 走快速逐层下钻，否则深度搜索"""
        if not selector:
            return None
        index = int(selector.get("index", 0) or 0)
        path = selector.get("path") or []

        node = win
        for step in path:
            if not isinstance(step, dict):
                return None
            index_step = int(step.get("index", 0) or 0)
            nxt = self._first_child_match(node, step, index_step)
            if nxt is None:
                # path 失效，退回全树搜索
                node = None
                break
            node = nxt

        if node is not None and path:
            hit = self._first_child_match(node, selector, index)
            if hit is not None:
                return hit
        return self._dfs_match(win, selector, index)

    def wait(self, win, selector: Dict[str, Any], timeout: Optional[float] = None) -> Optional[Any]:
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            control = self.locate(win, selector)
            if control is not None:
                return control
            if time.time() >= deadline:
                return None
            time.sleep(0.2)

    def snapshot(self, root, only_interactive: bool = True) -> List[Dict[str, Any]]:
        """扫描控件树，返回带祖先链和选择器的快照（供生成说明书）"""
        items: List[Dict[str, Any]] = []
        stack = [(root, [], 0)]
        visited = 0
        while stack and visited < 6000:
            control, ancestors, depth = stack.pop()
            visited += 1
            if ancestors:  # 跳过窗口自身
                info = self.describe(control)
                info["path"] = ancestors
                info["depth"] = depth
                info["selector"] = self.selector_of(control)
                if not only_interactive or _ctrl_type(info["control_type"]) in self.INTERACTIVE_TYPES:
                    if not info["offscreen"]:
                        items.append(info)
            if depth >= self.max_depth:
                continue
            children = self._children(control)
            # 根节点（窗口）不进入 path，从窗口的直接子级开始记录
            parent_selector = self.selector_of(control, children) if depth > 0 else None
            for child in reversed(children):
                child_ancestors = ancestors if parent_selector is None else ancestors + [parent_selector]
                stack.append((child, child_ancestors, depth + 1))
        return items

    def selector_of(self, control, siblings: Optional[List[Any]] = None) -> Dict[str, Any]:
        """把一个控件转成选择器（含同名兄弟的 index 消歧）"""
        selector: Dict[str, Any] = {}
        control_type = _call(lambda: control.ControlTypeName, "") or ""
        name = _call(lambda: control.Name, "") or ""
        automation_id = _call(lambda: control.AutomationId, "") or ""
        class_name = _call(lambda: control.ClassName, "") or ""
        if automation_id:
            selector["automation_id"] = automation_id
        if control_type:
            selector["control_type"] = control_type
        if name:
            selector["name"] = name
        if class_name:
            selector["class_name"] = class_name
        if siblings:
            same = [c for c in siblings if self._match(c, selector)]
            if len(same) > 1:
                for i, c in enumerate(same):
                    if _call(lambda: c.NativeWindowHandle, None) == _call(lambda: control.NativeWindowHandle, None):
                        selector["index"] = i
                        break
        return selector

    # ================= 动作 =================

    def _click(self, control, double: bool = False, right: bool = False) -> str:
        """优先用 Pattern 触发（不动鼠标），失败再退回控件点击"""
        if right:
            control.RightClick()
            return "right_click"
        # 双击/右键只能走鼠标，但坐标由 UIA 计算，不需要 OCR
        if double:
            control.DoubleClick()
            return "double_click"
        for getter, call in (
            ("GetInvokePattern", lambda p: p.Invoke()),
            ("GetTogglePattern", lambda p: p.Toggle()),
            ("GetSelectionItemPattern", lambda p: p.Select()),
            ("GetLegacyIAccessiblePattern", lambda p: p.DoDefaultAction()),
            ("GetExpandCollapsePattern", lambda p: p.Expand()),
        ):
            try:
                pattern = getattr(control, getter)()
                if pattern:
                    call(pattern)
                    return getter.replace("Get", "").replace("Pattern", "").lower()
            except Exception:
                continue
        control.Click()
        return "click"

    def _read_value(self, control) -> Any:
        try:
            value = control.GetValuePattern().Value
            if value not in (None, ""):
                return value
        except Exception:
            pass
        # 文档类控件（RichEdit/浏览器）用 TextPattern 才能读到正文
        try:
            text = control.GetTextPattern().DocumentRange.GetText(-1)
            if text:
                return text
        except Exception:
            pass
        # 老式控件（Win32 Edit）走 LegacyIAccessible
        try:
            value = control.GetLegacyIAccessiblePattern().Value
            if value:
                return value
        except Exception:
            pass
        return _call(lambda: control.Name, "")

    def act(self, win, action: str, selector: Optional[Dict[str, Any]] = None,
            params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """执行单个动作"""
        params = params or {}
        action = (action or "").lower()
        ensure_uia_thread()

        if action in ("activate", "focus", "minimize", "maximize", "restore", "close"):
            return self.window_action(win, action)
        if action == "list_windows":
            return {"success": True, "windows": self.list_windows()}
        if action in ("exists", "wait"):
            control = self.wait(win, selector or {}, params.get("timeout"))
            return {"success": control is not None, "exists": control is not None}
        if action == "snapshot":
            items = self.snapshot(win, only_interactive=params.get("only_interactive", True))
            return {"success": True, "controls": items, "count": len(items)}

        control = self.wait(win, selector or {}, params.get("timeout"))
        if control is None:
            return {"success": False, "error": f"控件未找到: {selector}"}

        try:
            if action == "click":
                how = self._click(control)
                return {"success": True, "action": how, "target": _call(lambda: control.Name, "")}
            if action == "double_click":
                how = self._click(control, double=True)
                return {"success": True, "action": how, "target": _call(lambda: control.Name, "")}
            if action == "right_click":
                how = self._click(control, right=True)
                return {"success": True, "action": how, "target": _call(lambda: control.Name, "")}
            if action == "set_value":
                value = params.get("value", params.get("text", ""))
                control.GetValuePattern().SetValue(str(value))
                return {"success": True, "action": "set_value", "value": value}
            if action == "get_value":
                return {"success": True, "value": self._read_value(control)}
            if action == "get_text":
                # 文档类控件的正文不在 Name 里，统一走多模式取值
                return {"success": True, "value": self._read_value(control)}
            if action == "toggle":
                control.GetTogglePattern().Toggle()
                return {"success": True, "action": "toggle"}
            if action == "select":
                control.GetSelectionItemPattern().Select()
                return {"success": True, "action": "select"}
            if action == "expand":
                control.GetExpandCollapsePattern().Expand()
                return {"success": True, "action": "expand"}
            if action == "collapse":
                control.GetExpandCollapsePattern().Collapse()
                return {"success": True, "action": "collapse"}
            if action == "focus":
                control.SetFocus()
                return {"success": True, "action": "focus"}
            if action in ("type", "send_keys"):
                control.SetFocus()
                text = params.get("text", params.get("keys", ""))
                auto.SendKeys(str(text), waitTime=params.get("interval", 0.02))
                return {"success": True, "action": "type", "text": text}
            if action == "hotkey":
                keys = params.get("keys", "")
                if isinstance(keys, (list, tuple)):
                    keys = "".join(f"{{{k}}}" for k in keys)
                auto.SendKeys(str(keys), waitTime=0.02)
                return {"success": True, "action": "hotkey", "keys": keys}
            if action == "describe":
                return {"success": True, "control": self.describe(control)}
            return {"success": False, "error": f"未知动作: {action}"}
        except Exception as e:
            return {"success": False, "error": str(e), "action": action}
