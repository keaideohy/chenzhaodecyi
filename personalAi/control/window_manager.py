# control/window_manager.py
import pygetwindow as gw
import pyautogui
import time
from typing import Optional, List, Dict, Tuple

class WindowManager:
    """
    窗口管理器 - 控制应用程序窗口
    """
    
    def __init__(self):
        self.last_active = None
        
    def list_windows(self) -> List[Dict]:
        """列出所有打开的窗口"""
        windows = []
        for w in gw.getAllWindows():
            if w.title and not w.isMinimized:
                windows.append({
                    "title": w.title,
                    "left": w.left,
                    "top": w.top,
                    "width": w.width,
                    "height": w.height,
                    "is_active": w.isActive,
                })
        return windows
    
    def find_window(self, title_contains: str) -> Optional[gw.Window]:
        """查找窗口"""
        windows = gw.getWindowsWithTitle(title_contains)
        return windows[0] if windows else None
    
    def activate_window(self, title_contains: str) -> bool:
        """激活窗口"""
        try:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                windows[0].activate()
                time.sleep(0.5)  # 等待窗口激活
                print(f"🪟 已激活窗口: {windows[0].title}")
                return True
        except Exception as e:
            print(f"❌ 激活窗口失败: {e}")
        return False
    
    def minimize_window(self, title_contains: str) -> bool:
        """最小化窗口"""
        try:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                windows[0].minimize()
                return True
        except:
            pass
        return False
    
    def maximize_window(self, title_contains: str) -> bool:
        """最大化窗口"""
        try:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                windows[0].maximize()
                return True
        except:
            pass
        return False
    
    def close_window(self, title_contains: str) -> bool:
        """关闭窗口"""
        try:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                windows[0].close()
                return True
        except:
            pass
        return False
    
    def resize_window(self, title_contains: str, width: int, height: int) -> bool:
        """调整窗口大小"""
        try:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                windows[0].resizeTo(width, height)
                return True
        except:
            pass
        return False
    
    def move_window(self, title_contains: str, x: int, y: int) -> bool:
        """移动窗口"""
        try:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                windows[0].moveTo(x, y)
                return True
        except:
            pass
        return False
    
    def get_window_position(self, title_contains: str) -> Optional[Tuple[int, int]]:
        """获取窗口位置"""
        windows = gw.getWindowsWithTitle(title_contains)
        if windows:
            return (windows[0].left, windows[0].top)
        return None
    
    def get_window_size(self, title_contains: str) -> Optional[Tuple[int, int]]:
        """获取窗口大小"""
        windows = gw.getWindowsWithTitle(title_contains)
        if windows:
            return (windows[0].width, windows[0].height)
        return None
    
    def wait_for_window(self, title_contains: str, timeout: int = 10) -> bool:
        """等待窗口出现"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            windows = gw.getWindowsWithTitle(title_contains)
            if windows:
                return True
            time.sleep(0.5)
        return False
    
    def get_active_window(self) -> Optional[Dict]:
        """获取当前活动窗口"""
        try:
            active = gw.getActiveWindow()
            if active:
                return {
                    "title": active.title,
                    "left": active.left,
                    "top": active.top,
                    "width": active.width,
                    "height": active.height
                }
        except:
            pass
        return None