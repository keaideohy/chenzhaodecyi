# -*- coding: utf-8 -*-
"""
软件插件

一个插件就是一个目录，丢进 plugins/apps/ 即可被识别，无需改代码：

    plugins/apps/<app_id>/
        app.json            清单：名称、别名、exe、启动方式、窗口定位
        spec.json           AI 控制说明书（已核准，执行只认这个）
        spec.pending.json   AI 提交的待审说明书（人工审核后合并）
        spec.history/       历史版本备份
        driver.py           可选：用 Python 写复杂操作

插件本身不含"视觉识别"，全部是控件级控制。
"""
import importlib.util
import json
import os
import subprocess
from typing import Any, Dict, List, Optional

from . import spec as spec_mod

MANIFEST_FILE = "app.json"
DRIVER_FILE = "driver.py"


class AppPlugin:
    """一个软件的插件实例"""

    def __init__(self, directory: str):
        self.dir = os.path.abspath(directory)
        self.app_id = os.path.basename(self.dir.rstrip("\\/"))
        self.manifest: Dict[str, Any] = {}
        self.spec: Dict[str, Any] = {}
        self._driver = None
        self.load()

    # ---------- 加载 ----------

    def load(self) -> "AppPlugin":
        manifest_path = os.path.join(self.dir, MANIFEST_FILE)
        if os.path.exists(manifest_path):
            try:
                with open(manifest_path, "r", encoding="utf-8") as f:
                    self.manifest = json.load(f)
            except Exception as e:
                print(f"[appctl] 清单读取失败 {manifest_path}: {e}")
                self.manifest = {}
        self.app_id = self.manifest.get("app_id") or self.app_id
        loaded = spec_mod.load(os.path.join(self.dir, spec_mod.SPEC_FILE))
        self.spec = loaded or spec_mod.new_spec(
            self.app_id, self.manifest.get("name", self.app_id))
        if not self.spec.get("window") and self.manifest.get("window"):
            self.spec["window"] = self.manifest["window"]
        return self

    def reload(self) -> "AppPlugin":
        return self.load()

    # ---------- 基本信息 ----------

    @property
    def name(self) -> str:
        return self.manifest.get("name") or self.spec.get("app_name") or self.app_id

    @property
    def aliases(self) -> List[str]:
        raw = self.manifest.get("aliases") or []
        return [self.app_id, self.name] + list(raw)

    @property
    def exe(self) -> str:
        return self.manifest.get("exe") or (self.manifest.get("window") or {}).get("exe") or ""

    @property
    def window_rule(self) -> Dict[str, Any]:
        rule = dict(self.manifest.get("window") or {})
        rule.update({k: v for k, v in (self.spec.get("window") or {}).items() if v})
        # exe 只作为兜底：已经有更精确的定位条件时不再叠加（appx 应用的进程名常常取不到）
        if self.exe and not any(rule.get(k) for k in
                                ("title_regex", "title", "class_name", "process_id")):
            rule["exe"] = self.exe
        return rule

    def matches(self, text: str) -> bool:
        text = (text or "").strip().lower()
        return bool(text) and any(text == a.lower() for a in self.aliases if a)

    # ---------- 说明书 ----------

    def save_spec(self) -> None:
        spec_mod.save(os.path.join(self.dir, spec_mod.SPEC_FILE), self.spec,
                      os.path.join(self.dir, spec_mod.HISTORY_DIR))

    def save_pending(self, pending: Dict[str, Any]) -> None:
        pending["status"] = "pending"
        pending["updated_at"] = spec_mod.now()
        pending["updated_by"] = pending.get("updated_by", "ai")
        spec_mod.save(os.path.join(self.dir, spec_mod.PENDING_FILE), pending)

    def load_pending(self) -> Optional[Dict[str, Any]]:
        return spec_mod.load(os.path.join(self.dir, spec_mod.PENDING_FILE))

    def pending_diff(self) -> Optional[Dict[str, List[str]]]:
        pending = self.load_pending()
        if not pending:
            return None
        return spec_mod.diff(self.spec, pending)

    def approve(self, accept: Optional[List[str]] = None) -> Dict[str, Any]:
        """人工核准：把待审说明书合并进正式说明书"""
        pending = self.load_pending()
        if not pending:
            raise FileNotFoundError("没有待审说明书")
        errors = spec_mod.validate(pending)
        if errors:
            raise ValueError("待审说明书校验失败: " + "; ".join(errors))
        merged = spec_mod.merge(self.spec, pending, accept)
        self.spec = merged
        self.save_spec()
        os.remove(os.path.join(self.dir, spec_mod.PENDING_FILE))
        self.load()
        return merged

    def reject_pending(self, reason: str = "") -> bool:
        """人工驳回：丢弃 AI 提交的待审版本"""
        path = os.path.join(self.dir, spec_mod.PENDING_FILE)
        if not os.path.exists(path):
            return False
        if reason:
            pending = self.load_pending() or {}
            pending["reject_reason"] = reason
            pending["status"] = "rejected"
            spec_mod.save(os.path.join(self.dir, spec_mod.HISTORY_DIR,
                                       f"rejected_{spec_mod.now().replace(':', '').replace(' ', '_')}.json"),
                          pending)
        os.remove(path)
        return True

    # ---------- 能力 ----------

    def capabilities(self, include_unapproved: bool = False) -> Dict[str, Any]:
        caps = self.spec.get("capabilities") or {}
        if include_unapproved:
            return caps
        return {k: v for k, v in caps.items() if (v.get("status") or "draft") == "approved"}

    def find_capability(self, query: str, include_unapproved: bool = False) -> Optional[str]:
        """按能力名 / 标题 / 描述模糊查找能力"""
        query = (query or "").strip()
        if not query:
            return None
        caps = self.capabilities(include_unapproved)
        if query in caps:
            return query
        q = query.lower()
        for name, cap in caps.items():
            haystack = " ".join([
                name, cap.get("title", ""), cap.get("description", ""),
                " ".join(cap.get("keywords", []) or []),
            ]).lower()
            if q in haystack:
                return name
        return None

    # ---------- 启动 ----------

    def launch_command(self) -> List[str]:
        launch = self.manifest.get("launch") or {}
        command = launch.get("command") or self.exe
        if not command:
            return []
        args = launch.get("args") or []
        if isinstance(args, str):
            args = [args]
        return [command] + [str(a) for a in args]

    def launch(self, timeout: float = 8.0) -> Dict[str, Any]:
        command = self.launch_command()
        if not command:
            return {"success": False, "error": "插件未配置启动命令"}
        try:
            subprocess.Popen(command)
        except Exception as e:
            return {"success": False, "error": f"启动失败: {e}"}
        return {"success": True, "command": command}

    # ---------- 自定义驱动 ----------

    def driver(self):
        """可选 driver.py：提供 run(capability, params, plugin) -> dict"""
        if self._driver is not None:
            return self._driver
        path = os.path.join(self.dir, DRIVER_FILE)
        if not os.path.exists(path):
            return None
        try:
            spec = importlib.util.spec_from_file_location(f"appctl_driver_{self.app_id}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self._driver = module
            return module
        except Exception as e:
            print(f"[appctl] driver 加载失败 {path}: {e}")
            return None
