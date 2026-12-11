# control/mouse_keyboard.py
import pyautogui
import time
import subprocess
import os
from typing import Tuple, List, Optional
import platform

class MouseKeyboard:
    """
    真正的键鼠控制器 - 可以模拟真实操作
    """
    
    def __init__(self):
        # 安全设置
        pyautogui.FAILSAFE = True  # 鼠标移动到左上角可紧急停止
        pyautogui.PAUSE = 0.5  # 每个操作后暂停0.5秒，更接近真人
        
        self.system = platform.system()
        
    def move_to(self, x: int, y: int, duration: float = 0.5):
        """移动鼠标到指定位置"""
        pyautogui.moveTo(x, y, duration=duration)
        print(f"鼠标移动到 ({x}, {y})")
    
    def click(self, x: Optional[int] = None, y: Optional[int] = None, 
              button: str = 'left', clicks: int = 1):
        """点击"""
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y, clicks=clicks, button=button)
                print(f"成功: 在 ({x}, {y}) 点击 {button} 按钮 {clicks} 次")
            else:
                pyautogui.click(clicks=clicks, button=button)
                print(f"成功: 在当前鼠标位置点击 {button} 按钮 {clicks} 次")
            return True
        except Exception as e:
            print(f"失败: 点击失败: {e}")
            return False
    
    def type_text(self, text: str, interval: float = 0.1):
        """输入文字（像真人一样打字）"""
        try:
            pyautogui.write(text, interval=interval)
            print(f"成功: 输入文字: {text}")
            return True
        except Exception as e:
            print(f"失败: 输入失败: {e}")
            return False
    
    def press_key(self, key: str):
        """按单个键"""
        pyautogui.press(key)
        print(f"按下: {key}")
    
    def hotkey(self, *keys):
        """组合键"""
        try:
            pyautogui.hotkey(*keys)
            print(f"成功: 组合键: {'+'.join(keys)}")
            return True
        except Exception as e:
            print(f"失败: 组合键失败: {e}")
            return False
    
    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None):
        """滚动鼠标"""
        if x is not None and y is not None:
            pyautogui.scroll(clicks, x, y)
        else:
            pyautogui.scroll(clicks)
        print(f"滚动: {clicks}")
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int, 
             duration: float = 0.5, button: str = 'left'):
        """拖拽"""
        pyautogui.moveTo(start_x, start_y)
        pyautogui.dragTo(end_x, end_y, duration=duration, button=button)
        print(f"从 ({start_x}, {start_y}) 拖拽到 ({end_x}, {end_y})")
    
    def get_position(self) -> Tuple[int, int]:
        """获取鼠标当前位置"""
        return pyautogui.position()
    
    def get_screen_size(self) -> Tuple[int, int]:
        """获取屏幕尺寸"""
        return pyautogui.size()
    
    def wait(self, seconds: float):
        """等待"""
        time.sleep(seconds)