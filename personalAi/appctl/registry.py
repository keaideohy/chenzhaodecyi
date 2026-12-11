# -*- coding: utf-8 -*-
"""
插件注册表

扫描 plugins/apps/ 下的所有目录。每个目录有 app.json 就算一个插件，
不需要注册代码，也不需要重启框架（可 reload）。
"""
import json
import os
import shutil
from typing import Dict, List, Optional

from .plugin import AppPlugin, MANIFEST_FILE, DRIVER_FILE
from . import spec as spec_mod

DEFAULT_APPS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plugins", "apps")

TEMPLATE_DIR = "_template"


class AppRegistry:
    def __init__(self, apps_dir: Optional[str] = None):
        self.apps_dir = os.path.abspath(apps_dir or DEFAULT_APPS_DIR)
        self.plugins: Dict[str, AppPlugin] = {}

    # ---------- 发现 ----------

    def discover(self, verbose: bool = False) -> Dict[str, AppPlugin]:
        self.plugins = {}
        if not os.path.isdir(self.apps_dir):
            if verbose:
                print(f"[appctl] 插件目录不存在: {self.apps_dir}")
            return self.plugins
        for entry in sorted(os.listdir(self.apps_dir)):
            if entry.startswith("_") or entry.startswith("."):
                continue
            path = os.path.join(self.apps_dir, entry)
            if not os.path.isdir(path):
                continue
            if not os.path.exists(os.path.join(path, MANIFEST_FILE)):
                continue
            try:
                plugin = AppPlugin(path)
                self.plugins[plugin.app_id.lower()] = plugin
                if verbose:
                    print(f"[appctl] 已加载插件: {plugin.app_id} ({plugin.name})")
            except Exception as e:
                print(f"[appctl] 插件加载失败 {entry}: {e}")
        return self.plugins

    def reload(self) -> Dict[str, AppPlugin]:
        return self.discover()

    def all(self) -> List[AppPlugin]:
        return list(self.plugins.values())

    # ---------- 查找 ----------

    def get(self, key: str) -> Optional[AppPlugin]:
        if not key:
            return None
        k = key.strip().lower()
        if k in self.plugins:
            return self.plugins[k]
        for plugin in self.plugins.values():
            if any(k == alias.lower() for alias in plugin.aliases):
                return plugin
        for plugin in self.plugins.values():
            if k in plugin.name.lower() or k in plugin.app_id.lower():
                return plugin
            if plugin.matches(k):
                return plugin
        return None

    # ---------- 创建 ----------

    def create(self, app_id: str, name: str = "", window_rule: Optional[Dict] = None,
               exe: str = "", launch: Optional[Dict] = None,
               aliases: Optional[List[str]] = None) -> AppPlugin:
        """新建插件目录（已存在则直接返回）"""
        existing = self.get(app_id)
        if existing:
            return existing

        path = os.path.join(self.apps_dir, app_id)
        os.makedirs(path, exist_ok=True)

        manifest = {
            "app_id": app_id,
            "name": name or app_id,
            "aliases": aliases or [],
            "exe": exe,
            "window": window_rule or ({"exe": exe} if exe else {}),
            "launch": launch or ({"command": exe, "args": []} if exe else {}),
            "backend": "uia",
            "plugin_version": 1,
        }
        with open(os.path.join(path, MANIFEST_FILE), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)

        driver_src = os.path.join(self.apps_dir, TEMPLATE_DIR, DRIVER_FILE)
        if os.path.exists(driver_src):
            try:
                shutil.copy2(driver_src, os.path.join(path, DRIVER_FILE))
            except Exception:
                pass

        plugin = AppPlugin(path)
        self.plugins[plugin.app_id.lower()] = plugin
        return plugin

    def ensure_template(self) -> None:
        """确保 _template 存在，供新建插件复制"""
        template = os.path.join(self.apps_dir, TEMPLATE_DIR)
        os.makedirs(template, exist_ok=True)
        spec_path = os.path.join(template, spec_mod.SPEC_FILE)
        if not os.path.exists(spec_path):
            skeleton = spec_mod.new_spec("example", "示例软件")
            skeleton["window"] = {"title_regex": "示例.*"}
            skeleton["capabilities"] = {
                "click_ok": {
                    "title": "按钮「确定」",
                    "description": "点击确定按钮，提交当前对话框。人写或 AI 优化后由人工审核。",
                    "status": "approved",
                    "keywords": ["确定", "ok"],
                    "params": {},
                    "steps": [{"action": "click", "selector": {
                        "control_type": "ButtonControl", "name": "确定"}}],
                }
            }
            with open(spec_path, "w", encoding="utf-8") as f:
                json.dump(skeleton, f, ensure_ascii=False, indent=2)
