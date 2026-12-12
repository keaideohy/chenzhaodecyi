# -*- coding: utf-8 -*-
"""
应用控制运行时

执行顺序：说明书（已核准）优先 -> 未命中才可能走视觉兜底。
这里的"执行"全部是控件级操作，不需要截图和 OCR。
"""
import json
import os
import re
import subprocess
import time
from typing import Any, Dict, List, Optional

from .backend_adb import AdbBackend
from .backend_uia import UIABackend, UIAError
from .backend_win32 import Win32Backend
from .plugin import AppPlugin
from .probe import SpecProbe, slug
from .registry import AppRegistry
from . import spec as spec_mod

BUILTIN_CAPABILITIES = {
    "@launch": "启动应用",
    "@activate": "激活窗口",
    "@minimize": "最小化窗口",
    "@maximize": "最大化窗口",
    "@restore": "还原窗口",
    "@close": "关闭窗口",
    "@snapshot": "扫描当前界面控件",
}


def resolve_launch_target(path: str) -> str:
    """快捷方式 .lnk -> 真实 exe；解析失败原样返回（启动时交给 shell 处理）"""
    if not path.lower().endswith(".lnk"):
        return path
    try:
        import pythoncom
        from win32com.client import Dispatch
        # 只初始化不反初始化：调用线程可能还在用 UIA/COM，反初始化会把整条线程的 COM 关掉
        pythoncom.CoInitialize()
        target = Dispatch("WScript.Shell").CreateShortcut(path).TargetPath
        if target and os.path.exists(target):
            return os.path.abspath(target)
    except Exception:
        pass
    try:
        completed = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "(New-Object -ComObject WScript.Shell).CreateShortcut($env:APPCTL_LNK).TargetPath"],
            env=dict(os.environ, APPCTL_LNK=path),
            capture_output=True, text=True, timeout=15)
        target = (completed.stdout or "").strip()
        if target and os.path.exists(target):
            return os.path.abspath(target)
    except Exception:
        pass
    return path


def fill_template(value: Any, params: Dict[str, Any]) -> Any:
    """把步骤里的 {{参数名}} 替换成实际参数"""
    if isinstance(value, str):
        def repl(match):
            key = match.group(1).strip()
            return str(params.get(key, ""))
        return re.sub(r"\{\{\s*([\w\u4e00-\u9fa5]+)\s*\}\}", repl, value)
    if isinstance(value, dict):
        return {k: fill_template(v, params) for k, v in value.items()}
    if isinstance(value, list):
        return [fill_template(v, params) for v in value]
    return value


class AppRuntime:
    def __init__(self, registry: AppRegistry, backend: Optional[UIABackend] = None):
        self.registry = registry
        self._backend = backend
        self._backend_error = ""
        self._win32: Optional[Win32Backend] = None
        self._adb: Optional[AdbBackend] = None

    @property
    def win32(self) -> Win32Backend:
        """系统级后端（进程/服务/注册表/注入等）"""
        if self._win32 is None:
            self._win32 = Win32Backend()
        return self._win32

    @property
    def adb(self) -> AdbBackend:
        """设备级后端（Android adb）；构造时不检查 adb 是否存在，报错留到执行时"""
        if self._adb is None:
            self._adb = AdbBackend()
        return self._adb

    @property
    def backend(self) -> UIABackend:
        if self._backend is None:
            try:
                self._backend = UIABackend()
            except UIAError as e:
                self._backend_error = str(e)
                raise
        return self._backend

    # ---------- 窗口 ----------

    def get_window(self, plugin: AppPlugin, auto_launch: bool = True,
                   timeout: float = 0.6) -> Any:
        rule = plugin.window_rule
        if not rule:
            raise UIAError(f"{plugin.app_id}: 未配置窗口定位规则")
        win = self.backend.find_window(rule, timeout=timeout)
        if win is not None or not auto_launch:
            return win
        if plugin.launch_command():
            plugin.launch()
            win = self.backend.find_window(rule, timeout=12)
        return win

    # ---------- 执行 ----------

    def execute(self, app_key: str, capability: str, params: Optional[Dict[str, Any]] = None,
                allow_unapproved: bool = False) -> Dict[str, Any]:
        params = params or {}
        started = time.time()

        if capability in BUILTIN_CAPABILITIES:
            return self._execute_builtin(app_key, capability, params)

        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用插件: {app_key}"}

        key = plugin.find_capability(capability, include_unapproved=allow_unapproved)
        if key is None:
            all_caps = plugin.capabilities(include_unapproved=True)
            if capability in all_caps:
                return {
                    "success": False,
                    "error": f"能力「{capability}」还未通过审核（状态: {all_caps[capability].get('status', 'draft')}），"
                             f"请先执行 /app approve {plugin.app_id}",
                }
            return {
                "success": False,
                "error": f"{plugin.app_id} 中没有能力「{capability}」，可用: "
                         f"{', '.join(list(plugin.capabilities())[:12])}",
            }

        cap = plugin.capabilities(include_unapproved=True)[key]
        if cap.get("status") != "approved" and not allow_unapproved:
            return {"success": False,
                    "error": f"能力「{key}」未审核通过，禁止执行"}

        # 必填参数校验（含危险动作的 confirm）
        missing = [name for name, meta in (cap.get("params") or {}).items()
                   if (meta or {}).get("required")
                   and params.get(name) in (None, "")]
        if missing:
            return {"success": False,
                    "error": f"缺少必填参数: {', '.join(missing)}，用法: /app run "
                             f"{plugin.app_id} {key} {{\"{missing[0]}\": ...}}"}

        # 系统级 / 设备级插件走各自后端，不需要窗口
        scope = plugin.manifest.get("scope") or "app"
        if scope in ("system", "device"):
            backend = self.win32 if scope == "system" else self.adb
            return self._execute_external(plugin, key, cap, params, started, backend)

        # 自定义 driver 优先
        driver = plugin.driver()
        if driver and hasattr(driver, "run"):
            try:
                result = driver.run(key, params, plugin)
                if isinstance(result, dict):
                    result.setdefault("success", True)
                    result["app"] = plugin.app_id
                    result["capability"] = key
                    result["elapsed"] = round(time.time() - started, 3)
                    return result
            except Exception as e:
                return {"success": False, "error": f"driver 执行失败: {e}"}

        try:
            win = self.get_window(plugin)
        except UIAError as e:
            return {"success": False, "error": str(e)}
        if win is None:
            return {"success": False, "error": f"{plugin.app_id} 窗口未打开"}

        results = []
        for step in cap.get("steps") or []:
            action = step.get("action", "")
            selector = step.get("selector") or {}
            step_params = fill_template(step.get("params") or {}, params)
            result = self.backend.act(win, action, selector, step_params)
            results.append({"action": action, **result})
            if not result.get("success"):
                break
            wait = step.get("wait_after")
            if wait:
                time.sleep(float(wait))

        ok = all(r.get("success") for r in results) if results else False
        return {
            "success": ok,
            "app": plugin.app_id,
            "capability": key,
            "title": cap.get("title", ""),
            "results": results,
            "elapsed": round(time.time() - started, 3),
            "error": "" if ok else (results[-1].get("error") if results else "没有可执行步骤"),
        }

    def _execute_external(self, plugin: AppPlugin, key: str, cap: Dict[str, Any],
                          params: Dict[str, Any], started: float,
                          backend: Any) -> Dict[str, Any]:
        """执行非窗口类后端（win32 / adb）的 action 步骤"""
        results = []
        for step in cap.get("steps") or []:
            action = step.get("action", "")
            step_params = fill_template(step.get("params") or {}, params)
            result = backend.act(action, step_params)
            results.append({"action": action, **result})
            if not result.get("success"):
                break
            wait = step.get("wait_after")
            if wait:
                time.sleep(float(wait))
        ok = all(r.get("success") for r in results) if results else False
        return {
            "success": ok,
            "app": plugin.app_id,
            "capability": key,
            "title": cap.get("title", ""),
            "results": results,
            "elapsed": round(time.time() - started, 3),
            "error": "" if ok else (results[-1].get("error") if results else "没有可执行步骤"),
        }

    def _execute_builtin(self, app_key: str, capability: str,
                         params: Dict[str, Any]) -> Dict[str, Any]:
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用插件: {app_key}"}

        # 内置能力全是窗口级操作，系统级/设备级插件没有窗口
        scope = plugin.manifest.get("scope") or "app"
        if scope != "app":
            return {"success": False,
                    "error": f"{plugin.app_id} 是 {scope} 级插件，不支持窗口类内置能力「{capability}」，"
                             f"可用能力见 /app capabilities {plugin.app_id}"}

        if capability == "@snapshot":
            win = self.backend.find_window(params.get("window") or {}, timeout=1)
            if win is None:
                return {"success": False, "error": "窗口未找到"}
            items = self.backend.snapshot(win, only_interactive=params.get("only_interactive", True))
            return {"success": True, "count": len(items), "controls": items}

        if capability == "@launch":
            # 启动不是窗口动作：已打开就直接切前台，没打开才拉起进程
            win = self.backend.find_window(plugin.window_rule, timeout=0.6)
            if win is not None:
                self.backend.window_action(win, "activate")
                return {"success": True, "app": plugin.app_id, "action": "activate",
                        "note": "窗口已打开，已切到前台"}
            launched = plugin.launch()
            if not launched.get("success"):
                result = dict(launched)
                result["app"] = plugin.app_id
                return result
            win = self.backend.find_window(plugin.window_rule, timeout=12)
            return {"success": win is not None, "app": plugin.app_id, "action": "launch",
                    "command": launched.get("command"),
                    "error": "" if win is not None else "进程已启动，但没等到窗口"}

        try:
            win = self.get_window(plugin)
        except UIAError as e:
            return {"success": False, "error": str(e)}
        if win is None:
            return {"success": False, "error": f"{plugin.app_id} 窗口未打开"}

        action = capability.lstrip("@")
        result = self.backend.window_action(win, action, params)
        result["app"] = plugin.app_id
        return result


class AppControlHub:
    """命令入口：/app 系列命令，供 CLI 和 Agent 共用"""

    HELP = """[应用控制 · 后门模式]
  /app list                     列出已装插件与能力
  /app windows                  列出当前窗口（含 exe / class）
  /app add <exe或快捷方式 或 标题> [id]  生成插件 + 扫描说明书草稿（GUI 可直接拖入 exe）
  /app probe <app>              重新扫描界面，新控件进待审
  /app spec <app>               查看说明书（人读格式）
  /app pending [app]            查看 AI 提交的待审变更
  /app approve <app> [能力..]   人工核准（可只核准部分能力）
  /app reject <app> [原因]      驳回待审说明书
  /app optimize <app>           AI 补充功能说明 -> 生成待审版本
  /app run <app> <能力> [json]  执行能力（只认已核准）
  /app capabilities <app>       列出某应用可执行能力
  /app template                 查看说明书/清单模板路径与用法
系统级: /app run windows_system <能力>  —— 进程/服务/注册表/电源/防火墙/DLL注入
        （系统插件在 plugins/apps/windows_system，危险能力默认 draft，需 approve 解锁）
设备级: /app run android_device <能力>  —— 安卓手机/模拟器的控件树、点击、输入、截图、装应用
        （设备插件在 plugins/apps/android_device，需要 adb 在 PATH 或设置 ADB_PATH）
说明: 说明书 spec.json 可直接人工编辑；AI 的修改只写 spec.pending.json，
      必须经 /app approve 才生效。"""

    def __init__(self, registry: Optional[AppRegistry] = None, runtime: Optional[AppRuntime] = None):
        self.registry = registry or AppRegistry()
        self.registry.discover()
        self.runtime = runtime or AppRuntime(self.registry)
        self.probe = SpecProbe(self.runtime.backend if self._uia_ok() else None)

    def _uia_ok(self) -> bool:
        try:
            _ = self.runtime.backend
            return True
        except UIAError:
            return False

    # ---------- 入口 ----------

    # ---------- 自然语言入口 ----------

    def try_natural(self, instruction: str) -> Optional[Dict[str, Any]]:
        """把"打开记事本的设置"这类指令直接映射到控件级能力

        只在能力没有必填参数时自动执行；带参数的能力留给显式 /app run，
        避免 AI 猜参数点错东西。匹配失败返回 None，由上层回退到视觉链路。
        """
        text = (instruction or "").strip()
        if not text:
            return None
        lower = text.lower()

        # 1. 说明书能力关键词匹配（取命中最多的）
        best = None
        for plugin in self.registry.all():
            for name, cap in plugin.capabilities().items():
                if any((p or {}).get("required") for p in (cap.get("params") or {}).values()):
                    continue
                score = sum(1 for kw in (cap.get("keywords") or []) if kw and kw in text)
                if score and (best is None or score > best[0]):
                    best = (score, plugin.app_id, name)
        if best:
            result = self.runtime.execute(best[1], best[2], {})
            if result.get("success"):
                result["matched_by"] = "spec-keyword"
                return result

        # 2. 打开/启动 <软件>（没有匹配到具体按钮时才启动整个应用）
        if any(w in text for w in ("打开", "启动", "运行")):
            for plugin in self.registry.all():
                if (plugin.manifest.get("scope") or "app") != "app":
                    continue
                if any(alias and alias.lower() in lower for alias in plugin.aliases):
                    result = self.runtime.execute(plugin.app_id, "@launch", {})
                    if result.get("success"):
                        return result
        return None

    # ---------- 命令解析 ----------

    def handle(self, line: str) -> Dict[str, Any]:
        line = (line or "").strip()
        if not line:
            return {"success": True, "result": self.HELP}
        head = line.split(None, 1)
        cmd = head[0].lower()
        rest = head[1] if len(head) > 1 else ""

        # run 的 JSON 参数可能带空格，整体取值，不按空格切分
        if cmd == "run":
            parts = rest.split(None, 2)
            args = [parts[0] if parts else "", parts[1] if len(parts) > 1 else "",
                    parts[2] if len(parts) > 2 else ""]
        else:
            args = rest.split()

        handlers = {
            "list": self._cmd_list,
            "apps": self._cmd_list,
            "windows": self._cmd_windows,
            "add": self._cmd_add,
            "install": self._cmd_add,
            "probe": self._cmd_probe,
            "spec": self._cmd_spec,
            "pending": self._cmd_pending,
            "approve": self._cmd_approve,
            "reject": self._cmd_reject,
            "optimize": self._cmd_optimize,
            "run": self._cmd_run,
            "capabilities": self._cmd_capabilities,
            "caps": self._cmd_capabilities,
            "template": self._cmd_template,
            "help": lambda *_: {"success": True, "result": self.HELP},
        }
        handler = handlers.get(cmd)
        if not handler:
            return {"success": False, "error": f"未知子命令: {cmd}\n{self.HELP}"}
        try:
            return handler(*args)
        except UIAError as e:
            return {"success": False,
                    "error": f"底层驱动不可用（pip install uiautomation）: {e}"}
        except Exception as e:
            return {"success": False, "error": f"{cmd} 执行失败: {e}"}

    # ---------- 各子命令 ----------

    def _cmd_list(self, *_) -> Dict[str, Any]:
        self.registry.reload()
        plugins = self.registry.all()
        if not plugins:
            return {"success": True,
                    "result": f"还没有插件。用 /app add <窗口标题或exe> 创建，目录: {self.registry.apps_dir}"}
        lines = [f"插件目录: {self.registry.apps_dir}", ""]
        for p in plugins:
            approved = len(p.capabilities())
            total = len(p.capabilities(include_unapproved=True))
            pending = "待审" if p.load_pending() else ""
            counts = spec_mod.count_by_status(p.spec)
            scope = p.manifest.get("scope") or "app"
            backend_name = p.manifest.get("backend") or ("uia" if scope == "app" else "")
            lines.append(
                f"  {p.app_id:<16} {p.name:<12} [{scope}/{backend_name}] 可执行 {approved}/{total}  "
                f"状态{counts or {}} {pending}  exe={p.exe or '-'}")
        return {"success": True, "result": "\n".join(lines)}

    def _cmd_windows(self, *_) -> Dict[str, Any]:
        wins = self.runtime.backend.list_windows()
        lines = [f"当前 {len(wins)} 个窗口:"]
        for w in sorted(wins, key=lambda x: x["name"].lower()):
            lines.append(f"  {w['name'][:48]:<50} exe={w['exe'] or '-':<20} class={w['class_name']}")
        return {"success": True, "result": "\n".join(lines)}

    def _cmd_add(self, target: str = "", app_id: str = "", *_) -> Dict[str, Any]:
        if not target:
            return {"success": False,
                    "error": "用法: /app add <exe/快捷方式路径 或 窗口标题关键词> [app_id]"}
        raw = os.path.expanduser(target.strip('"'))
        if os.path.isfile(raw):
            return self.install_from_path(raw, app_id)

        backend = self.runtime.backend
        rule = {"title_regex": re.escape(target)}
        win = backend.find_window(rule, timeout=2)
        if win is None:
            # 再用 exe 名或全窗口模糊匹配
            for w in backend.list_windows():
                if target.lower() in f"{w['name']} {w['exe']}".lower():
                    rule = {"exe": w["exe"]} if w["exe"] else {"title_regex": re.escape(w["name"])}
                    win = backend.find_window(rule, timeout=1)
                    break
        if win is None:
            return {"success": False,
                    "error": f"没找到匹配「{target}」的窗口，请先打开软件或用 /app windows 查看"}

        info = backend.describe(win, with_exe=True)
        exe = info.get("exe") or ""
        stem = os.path.splitext(exe)[0] or info["name"]
        inferred_id = app_id or slug(stem, "app").lower()
        # 窗口标题常是「文档1 - Word」这种格式，取最后一段当应用名更可读
        title = (info.get("name") or "").strip()
        display_name = title.split(" - ")[-1] if " - " in title else (title or stem)
        window_rule = {"exe": exe} if exe else {}
        if info.get("class_name"):
            window_rule["class_name"] = info["class_name"]

        plugin = self._find_plugin_by_exe(exe)
        existed = plugin is not None
        if plugin is None:
            plugin = self.registry.create(
                inferred_id,
                name=display_name,
                window_rule=window_rule,
                exe=exe,
                launch={"command": exe, "args": []} if exe else {},
            )
        return self._scan_and_save(plugin, win, window_rule, existed)

    # ---------- 从 exe / 快捷方式安装 ----------

    def install_from_path(self, path: str, app_id: str = "") -> Dict[str, Any]:
        """启动软件并生成插件 + 待审说明书（GUI 拖拽添加的入口）"""
        raw = os.path.abspath(os.path.expanduser((path or "").strip().strip('"')))
        if not os.path.isfile(raw):
            return {"success": False, "error": f"文件不存在: {raw}"}
        target = resolve_launch_target(raw)
        exe_name = os.path.basename(target) if target.lower().endswith(".exe") else ""

        backend = self.runtime.backend
        rule = {"exe": exe_name} if exe_name else {}
        # 已经打开就直接复用窗口，避免重复拉起进程
        win = backend.find_window(rule, timeout=0.5) if rule else None
        if win is None:
            before = self._window_pids(backend)
            try:
                os.startfile(raw)
            except OSError:
                subprocess.Popen([raw])
            win = backend.find_window(rule, timeout=15) if rule else None
            if win is None:
                win = self._wait_new_window(backend, before)

        info = backend.describe(win, with_exe=True) if win is not None else {}
        exe = info.get("exe") or exe_name
        title = (info.get("name") or "").strip()
        stem = os.path.splitext(exe or os.path.basename(raw))[0]
        display_name = title.split(" - ")[-1] if " - " in title else (title or stem)
        window_rule: Dict[str, Any] = {}
        if exe:
            window_rule["exe"] = exe
        if info.get("class_name"):
            window_rule["class_name"] = info["class_name"]

        if win is None and not exe:
            return {"success": False,
                    "error": f"已尝试启动 {os.path.basename(raw)}，但没定位到窗口。\n"
                             f"请先打开软件，再用 /app add <窗口标题> 添加"}

        plugin = self._find_plugin_by_exe(exe)
        existed = plugin is not None
        if plugin is None:
            plugin = self.registry.create(
                app_id or slug(stem, "app").lower(),
                name=display_name,
                window_rule=window_rule,
                exe=exe,
                launch={"command": target, "args": []},
            )
        if win is None:
            return {"success": True, "app_id": plugin.app_id, "existed": existed,
                    "pending": 0, "result": (
                        f"{'插件已存在' if existed else '已创建插件'}: {plugin.app_id}\n"
                        f"没能等到窗口，暂未扫描。打开软件后到「应用控制」页点「扫描界面」"
                        f"即可生成能力草稿")}
        return self._scan_and_save(plugin, win, window_rule, existed)

    def _find_plugin_by_exe(self, exe: str) -> Optional[AppPlugin]:
        exe_name = os.path.basename((exe or "").replace("/", "\\")).lower()
        if not exe_name:
            return None
        for plugin in self.registry.all():
            current = os.path.basename((plugin.exe or "").replace("/", "\\")).lower()
            if current and current == exe_name:
                return plugin
        return None

    @staticmethod
    def _window_pids(backend: Any) -> set:
        try:
            return {w.get("process_id") for w in backend.list_windows()}
        except Exception:
            return set()

    def _wait_new_window(self, backend: Any, before: set, timeout: float = 8.0) -> Any:
        """启动后按「新出现的窗口」兜底定位（快捷方式拉起子进程时 exe 名对不上）"""
        if not before:
            return None
        deadline = time.time() + timeout
        while time.time() < deadline:
            time.sleep(1.0)
            try:
                windows = backend.list_windows()
            except Exception:
                return None
            for info in windows:
                pid = info.get("process_id")
                if not pid or pid in before or not info.get("name"):
                    continue
                win = backend.find_window({"process_id": pid}, timeout=0.5)
                if win is not None:
                    return win
        return None

    def _scan_and_save(self, plugin: AppPlugin, win: Any,
                       window_rule: Dict[str, Any], existed: bool) -> Dict[str, Any]:
        spec = self.probe.build_spec(plugin.app_id, plugin.name, win, window_rule)
        plugin.save_pending(spec)
        total = len(spec.get("capabilities") or {})
        return {"success": True, "app_id": plugin.app_id, "existed": existed,
                "pending": total, "result": (
                    f"{'插件已存在' if existed else '已创建插件'}: {plugin.app_id}\n"
                    f"扫描到 {total} 个控件，已写入待审说明书\n"
                    f"下一步: 到「待审审批」页勾选核准，能力才可执行")}

    def _cmd_probe(self, app_key: str = "", *_) -> Dict[str, Any]:
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用: {app_key}"}
        win = self.runtime.get_window(plugin, auto_launch=False)
        if win is None:
            return {"success": False, "error": f"{plugin.app_id} 窗口未打开"}
        new_caps = self.probe.probe_window(win)
        pending = plugin.load_pending() or spec_mod.new_spec(plugin.app_id, plugin.name)
        approved_names = set((plugin.spec.get("capabilities") or {}).keys())
        kept = {k: v for k, v in (pending.get("capabilities") or {}).items()
                if k not in approved_names}
        pending["capabilities"] = self.probe.merge_capabilities(kept, new_caps)
        pending["window"] = plugin.window_rule
        pending["app_name"] = plugin.name
        pending["mode"] = "incremental"
        plugin.save_pending(pending)
        return {"success": True, "count": len(new_caps),
                "pending_total": len(pending["capabilities"]),
                "result": (
            f"{plugin.app_id}: 扫描到 {len(new_caps)} 个控件，待审能力合计 "
            f"{len(pending['capabilities'])} 个\n审批: /app approve {plugin.app_id}")}

    def _cmd_spec(self, app_key: str = "", *_) -> Dict[str, Any]:
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用: {app_key}"}
        return {"success": True, "result": spec_mod.render_text(plugin.spec)}

    def _cmd_capabilities(self, app_key: str = "", *_) -> Dict[str, Any]:
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用: {app_key}"}
        caps = plugin.capabilities()
        lines = [f"{plugin.app_id} 可执行能力 ({len(caps)}):"]
        lines.append(f"  内置: {', '.join(BUILTIN_CAPABILITIES)}")
        for name, cap in caps.items():
            lines.append(f"  {name:<28} {cap.get('title', '')}  — {cap.get('description', '')[:30]}")
        return {"success": True, "result": "\n".join(lines)}

    def _cmd_template(self, *_) -> Dict[str, Any]:
        tpl = os.path.join(self.registry.apps_dir, "_template")
        return {"success": True, "result": (
            f"说明书/清单模板目录: {tpl}\n"
            f"  应用级插件: app.json + spec.json（7 个动作示例，含复合步骤与快捷键）\n"
            f"  系统级插件: app.system.json + spec.system.json（含危险动作 confirm 写法）\n"
            f"  设备级插件: 参考 apps/android_device（scope=device + backend=adb）\n"
            f"新建插件: 复制该目录为 apps/<app_id>/，改 app_id 与 window，"
            f"再手写能力或 /app probe <app_id> 自动扫描")}

    def _cmd_pending(self, app_key: str = "", *_) -> Dict[str, Any]:
        plugins = [self.registry.get(app_key)] if app_key else self.registry.all()
        plugins = [p for p in plugins if p]
        if not plugins:
            return {"success": False, "error": "没有待审说明书"}
        blocks = []
        for plugin in plugins:
            pending = plugin.load_pending()
            if not pending:
                continue
            diff = spec_mod.diff(plugin.spec, pending)
            errors = spec_mod.validate(pending)
            block = [f"══ {plugin.app_id} 待审说明书 v{pending.get('updated_at', '')} ══",
                     f"新增 {len(diff['added'])}  修改 {len(diff['changed'])}  删除 {len(diff['removed'])}"]
            if errors:
                block.append(f"⚠ 校验问题: {'; '.join(errors[:5])}")
            for name in (diff["added"] + diff["changed"])[:40]:
                cap = pending["capabilities"][name]
                desc = (cap.get("description") or "").replace("\n", " ")[:70]
                block.append(f"  + {name}: {desc}")
            if diff["removed"]:
                block.append(f"  - 将被移除: {', '.join(diff['removed'][:10])}")
            block.append(f"审批: /app approve {plugin.app_id}    驳回: /app reject {plugin.app_id}")
            blocks.append("\n".join(block))
        if not blocks:
            return {"success": True, "result": "没有待审说明书"}
        return {"success": True, "result": "\n\n".join(blocks)}

    def _cmd_approve(self, app_key: str = "", accept: str = "", *_) -> Dict[str, Any]:
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用: {app_key}"}
        accept_list = [a for a in re.split(r"[,，\s]+", accept) if a] or None
        merged = plugin.approve(accept_list)
        return {"success": True, "result": (
            f"{plugin.app_id}: 已核准，说明书 v{merged.get('spec_version')}，"
            f"可执行能力 {len(plugin.capabilities())} 个")}

    def _cmd_reject(self, app_key: str = "", reason: str = "", *_) -> Dict[str, Any]:
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用: {app_key}"}
        ok = plugin.reject_pending(reason)
        return {"success": ok, "result": "已驳回" if ok else "", "error": "" if ok else "没有待审说明书"}

    def _cmd_optimize(self, app_key: str = "", *_) -> Dict[str, Any]:
        from .optimizer import SpecOptimizer
        plugin = self.registry.get(app_key)
        if plugin is None:
            return {"success": False, "error": f"未找到应用: {app_key}"}
        source = plugin.load_pending() or plugin.spec
        optimizer = SpecOptimizer()
        if not optimizer.available():
            return {"success": False, "error": (
                "AI 优化需要配置 API Key（DEEPSEEK_API_KEY 或 OPENAI_API_KEY）。\n"
                "未配置时可直接人工编辑 spec.json，或手工补充 description。")}
        optimized, summary = optimizer.optimize(source)
        plugin.save_pending(optimized)
        return {"success": True, "result": (
            f"{plugin.app_id}: AI 已补充 {summary} 个能力的说明，写入 spec.pending.json\n"
            f"请 /app pending {plugin.app_id} 检查后 /app approve {plugin.app_id}")}

    def _cmd_run(self, app_key: str = "", capability: str = "", params_json: str = "", *_) -> Dict[str, Any]:
        if not app_key or not capability:
            return {"success": False, "error": "用法: /app run <app> <能力> [json参数]"}
        params = {}
        if params_json:
            try:
                params = json.loads(params_json)
            except json.JSONDecodeError as e:
                return {"success": False, "error": f"参数不是合法 JSON: {e}"}
        result = self.runtime.execute(app_key, capability, params)
        return result if result.get("success") else {
            "success": False, "error": result.get("error", "执行失败"), "result": result}
