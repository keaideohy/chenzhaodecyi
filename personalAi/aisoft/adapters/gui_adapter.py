# -*- coding: utf-8 -*-
"""
GUI 适配器 - 控制桌面应用
"""
import time
from typing import Dict, Tuple, Optional
from .base_adapter import BaseAdapter

class GUIAdapter(BaseAdapter):
    """GUI 应用适配器"""
    
    def __init__(self, window_title: str = None, config: Dict = None):
        self.window_title = window_title
        self.config = config or {}
        self.element_map = {}
        self._initialized = False
        self._pyautogui_available = False
        self._gw_available = False
        
        # 尝试导入 pyautogui
        try:
            import pyautogui
            self.pyautogui = pyautogui
            self.pyautogui.FAILSAFE = True
            self.pyautogui.PAUSE = 0.3
            self._pyautogui_available = True
        except ImportError:
            print("[AISOFT] pyautogui 未安装，GUI 功能受限")
        
        # 尝试导入 pygetwindow
        try:
            import pygetwindow as gw
            self.gw = gw
            self._gw_available = True
        except ImportError:
            print("[AISOFT] pygetwindow 未安装，部分窗口功能受限")
    
    def initialize(self):
        """初始化 GUI 环境"""
        if self.window_title and self._gw_available:
            try:
                windows = self.gw.getWindowsWithTitle(self.window_title)
                if windows:
                    self.window = windows[0]
                    self._scan_elements()
                    self._initialized = True
                    return True
            except Exception as e:
                print(f"[AISOFT] 窗口初始化失败: {e}")
        self._initialized = True
        return False
    
    def _scan_elements(self):
        """扫描窗口元素（简化版）"""
        # 实际应用会使用 UI Automation
        self.element_map = {
            "window_activate": {"type": "action", "location": None},
            "click": {"type": "action", "location": (0, 0)},
            "type_text": {"type": "action", "location": None},
        }
    
    def execute(self, capability: str, params: Dict) -> Dict:
        """执行 GUI 操作"""
        if not self._pyautogui_available:
            return {"error": "pyautogui 不可用", "success": False}
        
        if not self._initialized:
            self.initialize()
        
        try:
            if capability == "click":
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.pyautogui.click(x, y)
                else:
                    self.pyautogui.click()
                return {"status": "clicked", "success": True, "x": x, "y": y}
            
            elif capability == "double_click":
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.pyautogui.doubleClick(x, y)
                else:
                    self.pyautogui.doubleClick()
                return {"status": "double_clicked", "success": True}
            
            elif capability == "right_click":
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.pyautogui.rightClick(x, y)
                else:
                    self.pyautogui.rightClick()
                return {"status": "right_clicked", "success": True}
            
            elif capability == "type_text":
                text = params.get("text", "")
                interval = params.get("interval", 0.05)
                self.pyautogui.write(text, interval=interval)
                return {"status": "typed", "text": text, "success": True}
            
            elif capability == "press_key":
                key = params.get("key", "")
                self.pyautogui.press(key)
                return {"status": "pressed", "key": key, "success": True}
            
            elif capability == "hotkey":
                keys = params.get("keys", [])
                if keys:
                    self.pyautogui.hotkey(*keys)
                return {"status": "hotkey", "keys": keys, "success": True}
            
            elif capability == "move_to":
                x = params.get("x", 0)
                y = params.get("y", 0)
                duration = params.get("duration", 0.5)
                self.pyautogui.moveTo(x, y, duration=duration)
                return {"status": "moved", "x": x, "y": y, "success": True}
            
            elif capability == "scroll":
                clicks = params.get("clicks", 3)
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.pyautogui.scroll(clicks, x=x, y=y)
                else:
                    self.pyautogui.scroll(clicks)
                return {"status": "scrolled", "clicks": clicks, "success": True}
            
            elif capability == "screenshot":
                path = params.get("path", "screenshot.png")
                self.pyautogui.screenshot(path)
                return {"status": "saved", "path": path, "success": True}
            
            else:
                return {"error": f"Unknown capability: {capability}", "success": False}
                
        except Exception as e:
            return {"error": str(e), "success": False}
    
    def to_native_format(self, capability: str, params: Dict) -> Tuple:
        """GUI 操作转换为原生格式"""
        return (capability, params)