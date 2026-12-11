# -*- coding: utf-8 -*-
"""
自动发现引擎 - 扫描软件能力生成 Manifest
"""
import json
import subprocess
import re
from typing import Dict, List, Optional, Any
from .probes import ProbeType

class AutoDiscover:
    """自动发现软件能力"""
    
    def __init__(self, target: str = None, software_type: str = None, config: Dict = None):
        self.target = target
        self.software_type = software_type
        self.config = config or {}
        self.manifest = {
            "id": software_type or "unknown",
            "version": "1.0",
            "capabilities": [],
            "metadata": {}
        }
    
    def discover(self) -> Dict:
        """执行发现流程"""
        print(f"[AISOFT] 开始自动发现: {self.software_type}")
        
        # 1. 尝试 REST API
        if self.config.get("rest_api"):
            result = self._discover_rest()
            if result:
                self.manifest["capabilities"].extend(result)
        
        # 2. 尝试 CLI
        if self.config.get("cli"):
            result = self._discover_cli()
            if result:
                self.manifest["capabilities"].extend(result)
        
        # 3. 尝试 GUI
        if self.config.get("gui"):
            result = self._discover_gui()
            if result:
                self.manifest["capabilities"].extend(result)
        
        # 4. 尝试 Windows 控件
        if self.config.get("windows"):
            result = self._discover_windows()
            if result:
                self.manifest["capabilities"].extend(result)
        
        print(f"[AISOFT] 发现 {len(self.manifest['capabilities'])} 个能力")
        return self.manifest
    
    def _discover_rest(self) -> List[Dict]:
        """从 REST API 发现能力"""
        base_url = self.config.get("rest_api", {}).get("base_url", "")
        capabilities = []
        
        # 尝试常见的 API 端点
        common_endpoints = [
            "/api/v1", "/api/docs", "/swagger", "/openapi.json",
            "/api/endpoints", "/api/resources"
        ]
        
        try:
            import requests
            for endpoint in common_endpoints:
                try:
                    resp = requests.get(base_url + endpoint, timeout=5)
                    if resp.status_code == 200:
                        data = resp.json()
                        # 解析 OpenAPI/Swagger
                        if "paths" in data:
                            for path, methods in data["paths"].items():
                                for method, details in methods.items():
                                    if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                                        capabilities.append({
                                            "type": "rest",
                                            "name": details.get("summary", f"{method.upper()} {path}"),
                                            "method": method.upper(),
                                            "path": path,
                                            "description": details.get("description", ""),
                                            "parameters": details.get("parameters", [])
                                        })
                        break
                except:
                    continue
        except ImportError:
            print("[AISOFT] requests 库未安装，跳过 REST 发现")
        
        return capabilities
    
    def _discover_cli(self) -> List[Dict]:
        """从 CLI 发现能力"""
        cli_config = self.config.get("cli", {})
        command = cli_config.get("command", "")
        args = cli_config.get("args", ["--help"])
        
        capabilities = []
        
        try:
            result = subprocess.run(
                [command] + args,
                capture_output=True,
                text=True,
                timeout=10
            )
            output = result.stdout + result.stderr
            
            # 解析 --help 输出
            commands = []
            options = []
            
            # 简单解析：查找命令行模式
            for line in output.split("\n"):
                line = line.strip()
                if line.startswith("-"):
                    options.append(line.split()[0])
                elif "命令" in line or "command" in line.lower():
                    match = re.search(r'[\w-]+', line)
                    if match:
                        commands.append(match.group())
            
            # 生成能力
            for cmd in commands[:20]:  # 限制数量
                capabilities.append({
                    "type": "cli",
                    "name": cmd,
                    "command": cmd,
                    "category": "command"
                })
            
            for opt in options[:30]:
                capabilities.append({
                    "type": "cli",
                    "name": opt,
                    "option": opt,
                    "category": "option"
                })
                
        except Exception as e:
            print(f"[AISOFT] CLI 发现失败: {e}")
        
        return capabilities
    
    def _discover_gui(self) -> List[Dict]:
        """从 GUI 发现能力（扫描可交互元素）"""
        gui_config = self.config.get("gui", {})
        window_title = gui_config.get("window_title", "")
        
        capabilities = []
        
        try:
            import pyautogui
            import pygetwindow as gw
            
            windows = gw.getWindowsWithTitle(window_title)
            if windows:
                window = windows[0]
                # 记录窗口基本信息
                capabilities.append({
                    "type": "gui",
                    "name": "window_activate",
                    "description": f"激活 {window_title} 窗口",
                    "params": []
                })
                
                # 常见 GUI 操作能力
                common_ops = [
                    {"name": "click", "description": "点击指定位置"},
                    {"name": "double_click", "description": "双击指定位置"},
                    {"name": "right_click", "description": "右键点击"},
                    {"name": "type_text", "description": "输入文本"},
                    {"name": "press_key", "description": "按键"},
                    {"name": "hotkey", "description": "组合键"},
                    {"name": "move_to", "description": "移动鼠标"},
                    {"name": "scroll", "description": "滚动"}
                ]
                
                for op in common_ops:
                    capabilities.append({
                        "type": "gui",
                        "name": op["name"],
                        "description": op["description"],
                        "params": ["x", "y"] if "move" in op["name"] or "click" in op["name"] else ["value"]
                    })
                    
        except ImportError as e:
            print(f"[AISOFT] pyautogui/pygetwindow 未安装: {e}")
        
        return capabilities
    
    def _discover_windows(self) -> List[Dict]:
        """Windows 控件发现"""
        win_config = self.config.get("windows", {})
        window_title = win_config.get("window_title", "")
        
        capabilities = []
        
        try:
            import win32gui
            import win32con
            
            # 查找窗口
            hwnd = win32gui.FindWindow(None, window_title)
            if hwnd:
                # 获取窗口类名
                class_name = win32gui.GetClassName(hwnd)
                capabilities.append({
                    "type": "windows",
                    "name": "window_info",
                    "hwnd": hwnd,
                    "class_name": class_name,
                    "description": f"窗口句柄: {hwnd}"
                })
                
                # 枚举子控件
                def callback(hwnd, results):
                    text = win32gui.GetWindowText(hwnd)
                    class_name = win32gui.GetClassName(hwnd)
                    if text:
                        results.append({
                            "hwnd": hwnd,
                            "text": text,
                            "class": class_name
                        })
                
                children = []
                win32gui.EnumChildWindows(hwnd, callback, children)
                
                for child in children[:50]:
                    capabilities.append({
                        "type": "windows_control",
                        "name": f"control_{child['hwnd']}",
                        "text": child['text'],
                        "class": child['class'],
                        "hwnd": child['hwnd'],
                        "description": f"控件: {child['text']}"
                    })
                    
        except ImportError:
            print("[AISOFT] win32gui 未安装，跳过 Windows 发现")
        except Exception as e:
            print(f"[AISOFT] Windows 发现失败: {e}")
        
        return capabilities
    
    def _learn_from_logs(self) -> List[Dict]:
        """从日志学习（扩展点）"""
        return []