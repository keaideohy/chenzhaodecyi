# -*- coding: utf-8 -*-
"""
Android adb 驱动

通过 adb 控制手机/模拟器：控件树（uiautomator dump）、点击、滑动、输入、
截图、应用启停与安装卸载。相当于 Android 上的"后门"——不需要往设备装任何东西，
只需要开 USB 调试（或 adb tcpip 无线连接）。

和设备无关的解析逻辑（XML -> 控件、选择器匹配、坐标换算）都是纯函数，
没有 adb 也能单测。
"""
import os
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any, Dict, List, Optional

# 需要 confirm=True 的动作
DANGEROUS = {
    "adb_shell", "install_apk", "uninstall_app", "reboot_device", "stop_app",
}

# 常见 adb 安装位置（Windows）
ADB_CANDIDATES = [
    os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Android\Sdk\platform-tools\adb.exe"),
    os.path.join(os.environ.get("USERPROFILE", ""), r"AppData\Local\Android\Sdk\platform-tools\adb.exe"),
    r"C:\platform-tools\adb.exe",
    r"C:\adb\adb.exe",
    r"D:\platform-tools\adb.exe",
    r"D:\adb\adb.exe",
]

BOUNDS_RE = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")

KEY_MAP = {
    "home": 3, "back": 4, "recent": 187, "power": 26, "menu": 82,
    "enter": 66, "delete": 67, "tab": 61, "escape": 111,
    "volume_up": 24, "volume_down": 25, "mute": 164,
    "wakeup": 224, "sleep": 223, "camera": 27,
}


class AdbError(RuntimeError):
    pass


class AdbBackend:
    """Android 设备控制后端"""

    def __init__(self, adb_path: Optional[str] = None, serial: str = "", timeout: int = 25):
        self._adb_path = adb_path or os.getenv("ADB_PATH", "")
        self.serial = serial or os.getenv("ANDROID_SERIAL", "")
        self.timeout = timeout
        self._resolved = ""

    # ---------------- 基础 ----------------

    def find_adb(self) -> str:
        if self._resolved:
            return self._resolved
        if self._adb_path and os.path.exists(self._adb_path):
            self._resolved = self._adb_path
            return self._resolved
        found = shutil.which("adb")
        if found:
            self._resolved = found
            return self._resolved
        for candidate in ADB_CANDIDATES:
            if candidate and os.path.exists(candidate):
                self._resolved = candidate
                return self._resolved
        return ""

    def available(self) -> bool:
        return bool(self.find_adb())

    def _run(self, args: List[str], timeout: Optional[int] = None,
             binary: bool = False) -> Any:
        adb = self.find_adb()
        if not adb:
            raise AdbError(
                "找不到 adb。请安装 Android Platform-Tools 并加入 PATH，"
                "或设置环境变量 ADB_PATH 指向 adb.exe")
        cmd = [adb]
        if self.serial:
            cmd += ["-s", self.serial]
        cmd += args
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            proc = subprocess.run(
                cmd, capture_output=True, timeout=timeout or self.timeout,
                creationflags=creationflags)
        except subprocess.TimeoutExpired:
            raise AdbError(f"adb 执行超时（{timeout or self.timeout}s）: {' '.join(args)}")
        except FileNotFoundError:
            raise AdbError(f"adb 不可执行: {adb}")
        if proc.returncode != 0 and not binary:
            err = (proc.stderr or b"").decode("utf-8", "ignore").strip()
            raise AdbError(err or f"adb 返回码 {proc.returncode}")
        return proc.stdout if binary else proc.stdout.decode("utf-8", "ignore")

    def _shell(self, command: str, timeout: Optional[int] = None) -> str:
        return self._run(["shell", command], timeout=timeout)

    def act(self, action: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        params = dict(params or {})
        action = (action or "").strip()
        serial = params.pop("serial", "") or ""
        previous = self.serial
        if serial:
            self.serial = serial

        confirm = params.get("confirm")
        if isinstance(confirm, str):
            confirm = confirm.strip().lower() in ("1", "true", "yes", "y", "是")
        try:
            if action in DANGEROUS and not confirm:
                return {"success": False,
                        "error": f"「{action}」是设备级危险动作，必须显式传 confirm=true",
                        "requires_confirmation": True}
            handler = getattr(self, f"_do_{action}", None)
            if handler is None:
                return {"success": False, "error": f"adb 后端不支持动作: {action}"}
            return handler(params)
        except AdbError as e:
            return {"success": False, "error": str(e)}
        except Exception as e:
            return {"success": False, "error": f"{type(e).__name__}: {e}"}
        finally:
            self.serial = previous

    # ---------------- 设备 ----------------

    def _do_devices(self, params: Dict[str, Any]) -> Dict[str, Any]:
        text = self._run(["devices", "-l"], timeout=10)
        devices = []
        for line in text.splitlines()[1:]:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            serial, state = parts[0], parts[1] if len(parts) > 1 else ""
            if state != "device":
                devices.append({"serial": serial, "state": state})
                continue
            info = {"serial": serial, "state": state}
            for item in parts[2:]:
                if ":" in item:
                    k, v = item.split(":", 1)
                    info[k] = v
            devices.append(info)
        return {"success": True, "count": len(devices), "devices": devices}

    def _do_connect(self, params: Dict[str, Any]) -> Dict[str, Any]:
        address = str(params.get("address", "")).strip()
        if not address:
            return {"success": False, "error": "需要 address，如 192.168.1.5:5555"}
        target = address if ":" in address else f"{address}:5555"
        out = self._run(["connect", target], timeout=15)
        return {"success": "connected" in out.lower(), "output": out.strip()}

    def _do_device_info(self, params: Dict[str, Any]) -> Dict[str, Any]:
        keys = ["ro.product.model", "ro.product.brand", "ro.build.version.release",
                "ro.build.version.sdk", "ro.serialno"]
        info = {}
        for key in keys:
            try:
                info[key.split(".")[-1]] = self._shell(f"getprop {key}").strip()
            except AdbError:
                info[key] = ""
        battery = ""
        try:
            battery = self._shell("dumpsys battery | grep level").strip()
        except AdbError:
            pass
        return {"success": True, "value": info, "battery": battery}

    # ---------------- 控件树 ----------------

    @staticmethod
    def parse_ui_xml(xml_text: str) -> List[Dict[str, Any]]:
        """把 uiautomator dump 的 XML 解析成扁平控件列表"""
        if not xml_text or "<hierarchy" not in xml_text:
            return []
        start = xml_text.find("<hierarchy")
        if start < 0:
            return []
        try:
            root = ET.fromstring(xml_text[start:])
        except ET.ParseError:
            return []

        nodes: List[Dict[str, Any]] = []
        for elem in root.iter("node"):
            bounds = BOUNDS_RE.search(elem.get("bounds", ""))
            if not bounds:
                continue
            x1, y1, x2, y2 = (int(v) for v in bounds.groups())
            nodes.append({
                "text": elem.get("text", "") or "",
                "resource_id": elem.get("resource-id", "") or "",
                "class_name": elem.get("class", "") or "",
                "content_desc": elem.get("content-desc", "") or "",
                "package": elem.get("package", "") or "",
                "clickable": elem.get("clickable") == "true",
                "enabled": elem.get("enabled") == "true",
                "bounds": [x1, y1, x2, y2],
                "center": [(x1 + x2) // 2, (y1 + y2) // 2],
            })
        return nodes

    @staticmethod
    def match_node(node: Dict[str, Any], selector: Dict[str, Any]) -> bool:
        """按选择器匹配控件；text/resource_id/content_desc/class_name 支持正则"""
        for key, node_key in (("text", "text"), ("resource_id", "resource_id"),
                              ("content_desc", "content_desc"), ("class_name", "class_name")):
            pattern = selector.get(key)
            if pattern:
                if not re.search(str(pattern), node.get(node_key, "")):
                    return False
        if selector.get("clickable") is True and not node.get("clickable"):
            return False
        if selector.get("enabled") is True and not node.get("enabled"):
            return False
        if not any(selector.get(k) for k in ("text", "resource_id", "content_desc",
                                             "class_name", "clickable", "enabled")):
            return False
        return True

    def _dump(self) -> List[Dict[str, Any]]:
        self._shell("uiautomator dump /sdcard/uidump.xml >/dev/null 2>&1")
        xml_text = self._run(["exec-out", "cat", "/sdcard/uidump.xml"], binary=True)
        if isinstance(xml_text, bytes):
            xml_text = xml_text.decode("utf-8", "ignore")
        return self.parse_ui_xml(xml_text)

    def _locate(self, selector: Dict[str, Any]) -> List[Dict[str, Any]]:
        nodes = self._dump()
        hits = [n for n in nodes if self.match_node(n, selector)]
        return hits

    def _do_dump_ui(self, params: Dict[str, Any]) -> Dict[str, Any]:
        nodes = self._dump()
        limit = int(params.get("limit") or 80)
        trimmed = []
        for node in nodes[:limit]:
            trimmed.append({
                "text": node["text"][:60],
                "resource_id": node["resource_id"].split("/")[-1],
                "class_name": node["class_name"].split(".")[-1],
                "content_desc": node["content_desc"][:40],
                "clickable": node["clickable"],
                "center": node["center"],
            })
        return {"success": True, "count": len(nodes), "controls": trimmed}

    def _do_find_control(self, params: Dict[str, Any]) -> Dict[str, Any]:
        raw = params.get("selector") or {}
        selector = {k: v for k, v in raw.items() if v not in (None, "")} if isinstance(raw, dict) else {}
        for key in ("text", "resource_id", "content_desc", "class_name"):
            value = params.get(key)
            if value not in (None, "") and not selector.get(key):
                selector[key] = value
        if not selector:
            return {"success": False,
                    "error": "需要 text / resource_id / content_desc / class_name 之一作为选择器"}
        hits = self._locate(selector)
        index = int(params.get("index") or 0)
        if not hits:
            return {"success": False, "error": f"未找到匹配控件: {selector}"}
        node = hits[min(index, len(hits) - 1)]
        return {"success": True, "count": len(hits), "control": node}

    # ---------------- 交互 ----------------

    def _resolve_point(self, params: Dict[str, Any]) -> List[int]:
        x, y = params.get("x"), params.get("y")
        if x not in (None, "") and y not in (None, ""):
            return [int(x), int(y)]
        raw = params.get("selector") or {}
        selector = {k: v for k, v in raw.items() if v not in (None, "")} if isinstance(raw, dict) else {}
        for key in ("text", "resource_id", "content_desc"):
            value = params.get(key)
            if value not in (None, "") and not selector.get(key):
                selector[key] = value
        if not selector:
            raise AdbError("需要 x/y 坐标，或 text/resource_id/content_desc/selector 定位")
        hits = self._locate(selector)
        if not hits:
            raise AdbError(f"未找到匹配控件: {selector}")
        index = int(params.get("index") or 0)
        return hits[min(index, len(hits) - 1)]["center"]

    def _do_tap(self, params: Dict[str, Any]) -> Dict[str, Any]:
        point = self._resolve_point(params)
        self._shell(f"input tap {point[0]} {point[1]}")
        return {"success": True, "point": point}

    def _do_long_press(self, params: Dict[str, Any]) -> Dict[str, Any]:
        point = self._resolve_point(params)
        duration = int(params.get("duration") or 800)
        self._shell(f"input swipe {point[0]} {point[1]} {point[0]} {point[1]} {duration}")
        return {"success": True, "point": point, "duration": duration}

    def _do_swipe(self, params: Dict[str, Any]) -> Dict[str, Any]:
        required = ("x1", "y1", "x2", "y2")
        if any(params.get(k) in (None, "") for k in required):
            direction = str(params.get("direction", "")).lower()
            size = (params.get("screen") or "1080x2400").split("x")
            width, height = int(size[0]), int(size[1])
            mapping = {
                "up": [width // 2, int(height * 0.75), width // 2, int(height * 0.25)],
                "down": [width // 2, int(height * 0.25), width // 2, int(height * 0.75)],
                "left": [int(width * 0.8), height // 2, int(width * 0.2), height // 2],
                "right": [int(width * 0.2), height // 2, int(width * 0.8), height // 2],
            }
            if direction not in mapping:
                return {"success": False, "error": "需要 x1/y1/x2/y2，或 direction=up/down/left/right"}
            x1, y1, x2, y2 = mapping[direction]
        else:
            x1, y1, x2, y2 = (int(params[k]) for k in required)
        duration = int(params.get("duration") or 300)
        self._shell(f"input swipe {x1} {y1} {x2} {y2} {duration}")
        return {"success": True, "from": [x1, y1], "to": [x2, y2], "duration": duration}

    @staticmethod
    def escape_input_text(text: str) -> str:
        """adb input text 的转义：空格转 %s，单引号包住避免 shell 解释"""
        escaped = str(text).replace(" ", "%s")
        escaped = escaped.replace("'", "'\\''")
        return f"'{escaped}'"

    def _do_input_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        text = str(params.get("text", ""))
        if not text:
            return {"success": False, "error": "需要 text"}
        if re.search(r"[^\x00-\x7f]", text):
            return {"success": False,
                    "error": "adb input text 不支持中文等非 ASCII 字符。"
                             "请在手机装 ADBKeyboard 后改用 adb_keyboard_text，或复制到剪贴板后长按粘贴"}
        target = params.get("target")
        selector = params.get("selector") if isinstance(params.get("selector"), dict) else {}
        if target or selector:
            try:
                self._do_tap({"selector": selector} if selector else {"text": str(target)})
                time.sleep(0.25)
            except AdbError:
                pass
        self._shell(f"input text {self.escape_input_text(text)}")
        return {"success": True, "text": text}

    def _do_adb_keyboard_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """通过 ADBKeyboard 输入任意字符（含中文），需设备安装该输入法并设为默认"""
        text = str(params.get("text", ""))
        if not text:
            return {"success": False, "error": "需要 text"}
        import base64
        payload = base64.b64encode(text.encode("utf-8")).decode("ascii")
        self._shell(f"am broadcast -a ADB_INPUT_B64 --es msg {payload}")
        return {"success": True, "text": text, "via": "ADBKeyboard"}

    def _do_key_event(self, params: Dict[str, Any]) -> Dict[str, Any]:
        key = params.get("key", "")
        code = KEY_MAP.get(str(key).lower()) if isinstance(key, str) else None
        if code is None:
            if str(key).isdigit():
                code = int(key)
            else:
                return {"success": False,
                        "error": f"未知按键: {key}，可用: {', '.join(sorted(KEY_MAP))}，或直接传数字键码"}
        times = int(params.get("times") or 1)
        for _ in range(max(1, min(times, 50))):
            self._shell(f"input keyevent {code}")
            time.sleep(0.05)
        return {"success": True, "key": key, "code": code, "times": times}

    def _do_unlock(self, params: Dict[str, Any]) -> Dict[str, Any]:
        self._shell("input keyevent 224")
        time.sleep(0.4)
        self._shell("input swipe 540 1800 540 600 300")
        return {"success": True, "note": "已亮屏并上滑；如有密码需自行处理"}

    def _do_screen_off(self, params: Dict[str, Any]) -> Dict[str, Any]:
        self._shell("input keyevent 223")
        return {"success": True}

    def _do_screenshot(self, params: Dict[str, Any]) -> Dict[str, Any]:
        data = self._run(["exec-out", "screencap", "-p"], binary=True)
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = params.get("path") or os.path.join(
            base, "logs", "screenshots",
            f"adb_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        return {"success": True, "path": path, "bytes": len(data)}

    # ---------------- 应用 ----------------

    def _do_start_app(self, params: Dict[str, Any]) -> Dict[str, Any]:
        package = str(params.get("package", "")).strip()
        activity = str(params.get("activity", "")).strip()
        if not package and not activity:
            return {"success": False, "error": "需要 package，或 package/activity"}
        if activity:
            self._shell(f"am start -n {package}/{activity}")
        else:
            self._shell(
                f"monkey -p {package} -c android.intent.category.LAUNCHER 1")
        time.sleep(0.8)
        return {"success": True, "package": package, "activity": activity}

    def _do_stop_app(self, params: Dict[str, Any]) -> Dict[str, Any]:
        package = str(params.get("package", "")).strip()
        if not package:
            return {"success": False, "error": "需要 package"}
        self._shell(f"am force-stop {package}")
        return {"success": True, "package": package}

    def _do_current_app(self, params: Dict[str, Any]) -> Dict[str, Any]:
        out = self._shell('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"')
        return {"success": True, "output": out.strip()[:400]}

    def _do_list_packages(self, params: Dict[str, Any]) -> Dict[str, Any]:
        keyword = str(params.get("keyword", "")).strip()
        cmd = "pm list packages -3" if params.get("third_party", True) else "pm list packages"
        out = self._shell(cmd)
        packages = [line.replace("package:", "").strip()
                    for line in out.splitlines() if line.strip()]
        if keyword:
            packages = [p for p in packages if keyword.lower() in p.lower()]
        return {"success": True, "count": len(packages), "packages": packages[:100]}

    def _do_install_apk(self, params: Dict[str, Any]) -> Dict[str, Any]:
        path = str(params.get("apk_path", "")).strip()
        if not path or not os.path.exists(path):
            return {"success": False, "error": f"APK 不存在: {path}"}
        args = ["install", "-r"]
        if params.get("grant_permissions"):
            args.append("-g")
        args.append(os.path.abspath(path))
        out = self._run(args, timeout=180)
        ok = "Success" in out
        return {"success": ok, "output": out.strip()[:400]}

    def _do_uninstall_app(self, params: Dict[str, Any]) -> Dict[str, Any]:
        package = str(params.get("package", "")).strip()
        if not package:
            return {"success": False, "error": "需要 package"}
        out = self._run(["uninstall", package], timeout=60)
        ok = "Success" in out
        return {"success": ok, "output": out.strip()[:300]}

    def _do_reboot_device(self, params: Dict[str, Any]) -> Dict[str, Any]:
        mode = str(params.get("mode", "")).strip()
        self._run(["reboot"] + ([mode] if mode else []), timeout=15)
        return {"success": True, "mode": mode or "normal"}

    def _do_adb_shell(self, params: Dict[str, Any]) -> Dict[str, Any]:
        command = str(params.get("command", "")).strip()
        if not command:
            return {"success": False, "error": "需要 command"}
        out = self._shell(command, timeout=int(params.get("timeout") or 30))
        return {"success": True, "output": out[:2000]}
