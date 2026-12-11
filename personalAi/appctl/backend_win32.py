# -*- coding: utf-8 -*-
"""
Windows 系统级驱动

和应用层的 UIA 驱动不同，这一层直接调 Win32 API / COM / 系统命令，
控制的是操作系统本身：剪贴板、音量、进程、服务、注册表、电源、防火墙、注入。

危险动作（DANGEROUS）必须显式传 confirm=True，且全部写审计日志到
logs/system_audit.jsonl。说明书里这些能力默认是 draft，要人工 approve 才能执行。
"""
import ctypes
import json
import os
import platform
import shutil
import subprocess
import time
import winreg
from ctypes import wintypes
from datetime import datetime
from typing import Any, Dict, List, Optional

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
user32 = ctypes.WinDLL("user32", use_last_error=True)
advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)

# 需要 confirm=True 的动作
DANGEROUS = {
    "process_kill", "service_control", "registry_write", "shutdown",
    "firewall_rule", "inject_dll", "load_driver",
}

# 虚拟键码
VK_CONTROL = 0x11
VK_V = 0x56
VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
KEYEVENTF_KEYUP = 0x0002

PROCESS_ALL_ACCESS = 0x1F0FFF
MEM_COMMIT_RESERVE = 0x3000
PAGE_READWRITE = 0x04
SC_MANAGER_ALL_ACCESS = 0xF003F
SERVICE_ALL_ACCESS = 0xF01FF
SERVICE_KERNEL_DRIVER = 0x00000001
SERVICE_DEMAND_START = 0x00000003
SERVICE_ERROR_NORMAL = 0x00000001


class SystemError_(RuntimeError):
    pass


class Win32Backend:
    """系统级动作执行器"""

    def __init__(self, audit_path: Optional[str] = None):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.audit_path = audit_path or os.path.join(base, "logs", "system_audit.jsonl")

    # ---------------- 审计 ----------------

    def _audit(self, action: str, params: Dict[str, Any], result: Dict[str, Any]) -> None:
        try:
            os.makedirs(os.path.dirname(self.audit_path), exist_ok=True)
            entry = {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "params": {k: ("***" if "pass" in k.lower() else v) for k, v in (params or {}).items()},
                "success": bool(result.get("success")),
                "error": result.get("error", ""),
            }
            with open(self.audit_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception:
            pass

    # ---------------- 统一入口 ----------------

    def act(self, action: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        params = params or {}
        action = (action or "").strip()

        confirm = params.get("confirm")
        if isinstance(confirm, str):
            confirm = confirm.strip().lower() in ("1", "true", "yes", "y", "是")
        if action in DANGEROUS and not confirm:
            result = {
                "success": False,
                "error": f"「{action}」是系统级危险动作，必须显式传 confirm=true",
                "requires_confirmation": True,
            }
            self._audit(action, params, result)
            return result

        handler = getattr(self, f"_do_{action}", None)
        if handler is None:
            return {"success": False, "error": f"系统后端不支持动作: {action}"}

        try:
            result = handler(params)
        except Exception as e:
            result = {"success": False, "error": f"{type(e).__name__}: {e}"}
        self._audit(action, params, result)
        return result

    # ---------------- 剪贴板 ----------------

    def _do_clipboard_set(self, params: Dict[str, Any]) -> Dict[str, Any]:
        import win32clipboard
        text = str(params.get("text", ""))
        win32clipboard.OpenClipboard()
        try:
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text, win32clipboard.CF_UNICODETEXT)
        finally:
            win32clipboard.CloseClipboard()
        return {"success": True, "params": {"text": text[:200]}}

    def _do_clipboard_get(self, params: Dict[str, Any]) -> Dict[str, Any]:
        import win32clipboard
        win32clipboard.OpenClipboard()
        try:
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                text = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
            else:
                text = ""
        finally:
            win32clipboard.CloseClipboard()
        return {"success": True, "value": text}

    # ---------------- 输入注入 ----------------

    def _do_send_keys(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """按键序列，如 "{Ctrl}v"；用 keybd_event 触发全局输入"""
        keys = str(params.get("keys", ""))
        ctrl = keys.lower().startswith("ctrl+")
        key = keys.split("+")[-1]
        vk = ord(key.upper()) if len(key) == 1 else int(params.get("vk", 0))
        if ctrl:
            user32.keybd_event(VK_CONTROL, 0, 0, 0)
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
        if ctrl:
            user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
        return {"success": True, "keys": keys}

    def _do_paste_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """通用文本输入：写入剪贴板后 Ctrl+V，支持中文"""
        self._do_clipboard_set({"text": params.get("text", "")})
        apply_to = params.get("window")
        if apply_to:
            self._do_window_focus({"title": apply_to})
            time.sleep(0.2)
        user32.keybd_event(VK_CONTROL, 0, 0, 0)
        user32.keybd_event(VK_V, 0, 0, 0)
        user32.keybd_event(VK_V, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
        return {"success": True, "text": str(params.get("text", ""))[:100]}

    # ---------------- 音量 / 锁屏 ----------------

    def _volume_press(self, vk: int, times: int = 1) -> None:
        for _ in range(times):
            user32.keybd_event(vk, 0, 0, 0)
            user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
            time.sleep(0.01)

    def _do_volume_set(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """近似设置音量：先降到 0 再升到目标（每次按键约 2%）"""
        level = max(0, min(100, int(params.get("level", 50))))
        self._volume_press(VK_VOLUME_DOWN, 52)
        self._volume_press(VK_VOLUME_UP, max(0, level // 2))
        return {"success": True, "volume": level, "note": "通过音量键调节，精度约 ±2%"}

    def _do_volume_mute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        self._volume_press(VK_VOLUME_MUTE, 1)
        return {"success": True, "action": "mute_toggle"}

    def _do_lock_screen(self, params: Dict[str, Any]) -> Dict[str, Any]:
        ok = bool(user32.LockWorkStation())
        return {"success": ok, "error": "" if ok else "锁屏调用失败"}

    def _do_screenshot(self, params: Dict[str, Any]) -> Dict[str, Any]:
        from PIL import ImageGrab
        path = params.get("path") or os.path.join(
            os.path.dirname(self.audit_path), "screenshots",
            f"sys_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        image = ImageGrab.grab(all_screens=True)
        image.save(path)
        return {"success": True, "path": path, "size": image.size}

    # ---------------- 系统信息 ----------------

    def _do_system_info(self, params: Dict[str, Any]) -> Dict[str, Any]:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        mem = MEMORYSTATUSEX()
        mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        total_gb = round(mem.ullTotalPhys / 1024 ** 3, 1)
        avail_gb = round(mem.ullAvailPhys / 1024 ** 3, 1)
        disk = shutil.disk_usage("C:\\")
        uptime_h = round(ctypes.windll.kernel32.GetTickCount64() / 3600000, 1)
        return {
            "success": True,
            "value": {
                "系统": f"{platform.system()} {platform.release()} ({platform.version()})",
                "计算机名": platform.node(),
                "CPU": platform.processor() or platform.machine(),
                "内存": f"总 {total_gb}GB / 可用 {avail_gb}GB（占用 {mem.dwMemoryLoad}%）",
                "C盘": f"总 {round(disk.total / 1024 ** 3, 1)}GB / 可用 {round(disk.free / 1024 ** 3, 1)}GB",
                "开机时长": f"{uptime_h} 小时",
                "Python": platform.python_version(),
            },
        }

    # ---------------- 进程 ----------------

    def _do_process_list(self, params: Dict[str, Any]) -> Dict[str, Any]:
        rows: List[Dict[str, Any]] = []
        wmi = self._wmi()
        query = "select ProcessId,Name,WorkingSetSize from Win32_Process"
        keyword = (params.get("keyword") or "").lower()
        for proc in wmi.ExecQuery(query):
            name = proc.Name or ""
            if keyword and keyword not in name.lower():
                continue
            rows.append({
                "pid": proc.ProcessId,
                "name": name,
                "mem_mb": round(int(proc.WorkingSetSize or 0) / 1024 ** 2, 1),
            })
        rows.sort(key=lambda r: -r["mem_mb"])
        limit = int(params.get("limit", 30))
        return {"success": True, "count": len(rows), "processes": rows[:limit]}

    @staticmethod
    def _wmi():
        import win32com.client
        return win32com.client.GetObject("winmgmts:")

    def _do_process_kill(self, params: Dict[str, Any]) -> Dict[str, Any]:
        pid = params.get("pid")
        name = params.get("name")
        if not pid and not name:
            return {"success": False, "error": "需要 pid 或 name"}
        if name and "." not in str(name):
            name = f"{name}.exe"
        cmd = ["taskkill", "/F"]
        cmd += ["/PID", str(pid)] if pid else ["/IM", str(name)]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="gbk", errors="ignore")
        return {"success": proc.returncode == 0,
                "output": (proc.stdout or proc.stderr).strip()[:300]}

    # ---------------- 服务 ----------------

    def _do_service_control(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = str(params.get("name", "")).strip()
        action = str(params.get("action", "query")).lower()
        if not name:
            return {"success": False, "error": "需要服务名 name"}
        if action == "list":
            proc = subprocess.run(["sc", "query", "type=", "service", "state=", "all"],
                                  capture_output=True, text=True, encoding="gbk", errors="ignore")
            return {"success": True, "output": proc.stdout[:2000]}
        if action not in ("start", "stop", "query", "restart"):
            return {"success": False, "error": f"不支持的服务操作: {action}"}
        if action == "restart":
            subprocess.run(["sc", "stop", name], capture_output=True, text=True,
                           encoding="gbk", errors="ignore")
            time.sleep(1)
            action = "start"
        proc = subprocess.run(["sc", action, name], capture_output=True, text=True,
                              encoding="gbk", errors="ignore")
        ok = proc.returncode == 0
        return {"success": ok, "action": action, "service": name,
                "output": (proc.stdout or proc.stderr).strip()[:300],
                "error": "" if ok else "可能未以管理员身份运行"}

    # ---------------- 注册表 ----------------

    HIVES = {
        "HKCU": winreg.HKEY_CURRENT_USER,
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
        "HKCR": winreg.HKEY_CLASSES_ROOT,
        "HKU": winreg.HKEY_USERS,
    }

    def _parse_reg_path(self, path: str):
        parts = path.split("\\", 1)
        if len(parts) != 2 or parts[0].upper() not in self.HIVES:
            raise SystemError_("注册表路径格式应为 HKLM\\Software\\...")
        return self.HIVES[parts[0].upper()], parts[1]

    @staticmethod
    def _jsonable(value):
        if isinstance(value, bytes):
            return value.hex()[:128]
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        return str(value)

    def _do_registry_read(self, params: Dict[str, Any]) -> Dict[str, Any]:
        hive, sub = self._parse_reg_path(str(params.get("path", "")))
        name = params.get("name")
        with winreg.OpenKey(hive, sub) as key:
            if name:
                value, _ = winreg.QueryValueEx(key, name)
                return {"success": True, "value": self._jsonable(value)}
            values = {}
            i = 0
            while True:
                try:
                    vname, vdata, _ = winreg.EnumValue(key, i)
                except OSError:
                    break
                values[vname] = self._jsonable(vdata)
                i += 1
            return {"success": True, "values": values}

    REG_TYPES = {
        "str": winreg.REG_SZ,
        "dword": winreg.REG_DWORD,
        "qword": winreg.REG_QWORD,
        "expand": winreg.REG_EXPAND_SZ,
    }

    def _do_registry_write(self, params: Dict[str, Any]) -> Dict[str, Any]:
        hive, sub = self._parse_reg_path(str(params.get("path", "")))
        name = str(params.get("name", ""))
        value = params.get("value")
        reg_type = self.REG_TYPES.get(str(params.get("type", "str")).lower(), winreg.REG_SZ)
        if reg_type == winreg.REG_DWORD:
            value = int(value)
        with winreg.CreateKeyEx(hive, sub, 0, winreg.KEY_WRITE) as key:
            winreg.SetValueEx(key, name, 0, reg_type, value)
        return {"success": True, "path": params.get("path"), "name": name, "value": value}

    # ---------------- 电源 ----------------

    def _do_shutdown(self, params: Dict[str, Any]) -> Dict[str, Any]:
        mode = str(params.get("mode", "关机"))
        delay = int(params.get("delay", 0))
        mapping = {
            "关机": ["shutdown", "/s", "/t", str(delay)],
            "重启": ["shutdown", "/r", "/t", str(delay)],
            "注销": ["shutdown", "/l"],
            "睡眠": ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
        }
        cmd = mapping.get(mode)
        if not cmd:
            return {"success": False, "error": f"不支持的电源操作: {mode}"}
        subprocess.Popen(cmd)
        return {"success": True, "mode": mode, "delay": delay}

    # ---------------- 窗口 ----------------

    def _do_window_focus(self, params: Dict[str, Any]) -> Dict[str, Any]:
        title = str(params.get("title", ""))
        import win32gui
        import win32con
        matches = []

        def collect(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                name = win32gui.GetWindowText(hwnd)
                if name and title.lower() in name.lower():
                    matches.append((hwnd, name))
            return True

        win32gui.EnumWindows(collect, None)
        if not matches:
            return {"success": False, "error": f"未找到标题含「{title}」的窗口"}
        hwnd, name = matches[0]
        try:
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
        except Exception as e:
            return {"success": False, "error": f"聚焦失败: {e}"}
        return {"success": True, "window": name}

    # ---------------- 启动 / URI ----------------

    def _do_start_program(self, params: Dict[str, Any]) -> Dict[str, Any]:
        target = str(params.get("path", "")).strip()
        if not target:
            return {"success": False, "error": "需要 path"}
        args = params.get("args") or []
        if isinstance(args, str):
            args = [args]
        subprocess.Popen([target] + [str(a) for a in args])
        return {"success": True, "path": target}

    def _do_open_uri(self, params: Dict[str, Any]) -> Dict[str, Any]:
        uri = str(params.get("uri", "")).strip()
        if not uri:
            return {"success": False, "error": "需要 uri"}
        os.startfile(uri)
        return {"success": True, "uri": uri}

    def _do_open_settings(self, params: Dict[str, Any]) -> Dict[str, Any]:
        page = str(params.get("page", "")).strip()
        uri = f"ms-settings:{page}" if page else "ms-settings:"
        os.startfile(uri)
        return {"success": True, "uri": uri}

    # ---------------- 防火墙 ----------------

    def _do_firewall_rule(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = str(params.get("name", "")).strip()
        if not name:
            return {"success": False, "error": "需要规则名 name"}
        action = str(params.get("action", "add")).lower()
        if action == "delete":
            cmd = ["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"]
        else:
            direction = str(params.get("direction", "in"))
            rule_action = str(params.get("rule_action", "allow"))
            program = str(params.get("program", "")).strip()
            cmd = ["netsh", "advfirewall", "firewall", "add", "rule", f"name={name}",
                   f"dir={direction}", f"action={rule_action}"]
            if program:
                cmd.append(f"program={program}")
            else:
                cmd.append("protocol=any")
            cmd.append("enable=yes")
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="gbk", errors="ignore")
        ok = proc.returncode == 0
        return {"success": ok, "output": (proc.stdout or proc.stderr).strip()[:400],
                "error": "" if ok else "需要管理员权限"}

    # ---------------- 注入（最高档，需 confirm） ----------------

    def _do_inject_dll(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """把 DLL 注入到目标进程（CreateRemoteThread + LoadLibraryW）

        这是杀软重点关注的行为，仅在明确知情时使用。
        """
        pid = int(params.get("pid", 0) or 0)
        dll = str(params.get("dll_path", "")).strip()
        if not pid or not dll:
            return {"success": False, "error": "需要 pid 和 dll_path"}
        if not os.path.exists(dll):
            return {"success": False, "error": f"DLL 不存在: {dll}"}
        dll = os.path.abspath(dll)

        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.VirtualAllocEx.restype = wintypes.LPVOID
        kernel32.VirtualAllocEx.argtypes = [wintypes.HANDLE, wintypes.LPVOID, ctypes.c_size_t,
                                            wintypes.DWORD, wintypes.DWORD]
        kernel32.WriteProcessMemory.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.LPCVOID,
                                                ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
        kernel32.GetModuleHandleW.restype = wintypes.HMODULE
        kernel32.GetProcAddress.restype = wintypes.LPVOID
        kernel32.GetProcAddress.argtypes = [wintypes.HMODULE, wintypes.LPCSTR]
        kernel32.CreateRemoteThread.restype = wintypes.HANDLE
        kernel32.CreateRemoteThread.argtypes = [wintypes.HANDLE, wintypes.LPVOID, ctypes.c_size_t,
                                                wintypes.LPVOID, wintypes.LPVOID, wintypes.DWORD,
                                                wintypes.LPVOID]

        handle = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
        if not handle:
            return {"success": False, "error": f"OpenProcess 失败（错误码 {ctypes.get_last_error()}），多为权限不足"}
        try:
            payload = dll.encode("utf-16-le") + b"\x00\x00"
            remote = kernel32.VirtualAllocEx(handle, None, len(payload),
                                             MEM_COMMIT_RESERVE, PAGE_READWRITE)
            if not remote:
                return {"success": False, "error": "VirtualAllocEx 失败"}
            written = ctypes.c_size_t(0)
            kernel32.WriteProcessMemory(handle, remote, payload, len(payload), ctypes.byref(written))
            load_library = kernel32.GetProcAddress(kernel32.GetModuleHandleW("kernel32.dll"),
                                                   b"LoadLibraryW")
            thread = kernel32.CreateRemoteThread(handle, None, 0, load_library, remote, 0, None)
            if not thread:
                return {"success": False, "error": f"CreateRemoteThread 失败（错误码 {ctypes.get_last_error()}）"}
            kernel32.WaitForSingleObject(thread, 5000)
            return {"success": True, "pid": pid, "dll": dll, "note": "已注入，若目标进程为 32 位需换 32 位 DLL"}
        finally:
            kernel32.CloseHandle(handle)

    def _do_load_driver(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """注册并启动内核驱动服务（需要管理员 + 驱动签名）"""
        path = str(params.get("sys_path", "")).strip()
        name = str(params.get("service_name", "personalai_driver")).strip()
        if not path or not os.path.exists(path):
            return {"success": False, "error": f"驱动文件不存在: {path}"}
        path = os.path.abspath(path)

        advapi32.OpenSCManagerW.restype = wintypes.HANDLE
        advapi32.CreateServiceW.restype = wintypes.HANDLE
        manager = advapi32.OpenSCManagerW(None, None, SC_MANAGER_ALL_ACCESS)
        if not manager:
            return {"success": False, "error": "OpenSCManager 失败，需要管理员权限"}
        try:
            service = advapi32.CreateServiceW(
                manager, name, name, SERVICE_ALL_ACCESS, SERVICE_KERNEL_DRIVER,
                SERVICE_DEMAND_START, SERVICE_ERROR_NORMAL, path, None, None, None, None, None)
            if not service:
                code = ctypes.get_last_error()
                hint = "（服务可能已存在，或驱动签名校验失败）" if code == 1073 else ""
                return {"success": False, "error": f"CreateService 失败，错误码 {code}{hint}"}
            ok = bool(advapi32.StartServiceW(service, 0, None))
            code = ctypes.get_last_error()
            advapi32.CloseServiceHandle(service)
            return {"success": ok,
                    "service": name,
                    "error": "" if ok else f"StartService 失败，错误码 {code}（577=签名无效）"}
        finally:
            advapi32.CloseServiceHandle(manager)
