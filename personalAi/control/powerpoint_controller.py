# -*- coding: utf-8 -*-
import time
import pyautogui
from typing import Optional

class PowerPointController:
    """
    PowerPoint控制器 - 管理PowerPoint应用的状态和操作
    """
    
    def __init__(self, mouse_keyboard):
        self.mouse = mouse_keyboard
        self.is_open = False
    
    def open_powerpoint(self) -> bool:
        """打开PowerPoint"""
        try:
            import subprocess
            import os
            import glob
            
            # 查找PowerPoint可执行文件
            ppt_paths = [
                r"C:\Program Files\Microsoft Office\root\Office*\POWERPNT.EXE",
                r"C:\Program Files (x86)\Microsoft Office\root\Office*\POWERPNT.EXE",
            ]
            
            ppt_exe = None
            for path in ppt_paths:
                matches = glob.glob(path)
                if matches:
                    ppt_exe = matches[0]
                    break
            
            if ppt_exe:
                subprocess.Popen([ppt_exe])
                self.is_open = True
                return True
            else:
                # 尝试使用os.startfile
                os.startfile("powerpnt.exe")
                self.is_open = True
                return True
                
        except Exception as e:
            print(f"❌ 打开PowerPoint失败: {e}")
            return False
    
    def close_powerpoint(self) -> bool:
        """关闭PowerPoint"""
        try:
            pyautogui.hotkey('alt', 'f4')
            time.sleep(1)
            self.is_open = False
            return True
        except Exception as e:
            print(f"❌ 关闭PowerPoint失败: {e}")
            return False
    
    def new_presentation(self) -> bool:
        """新建演示文稿"""
        try:
            pyautogui.hotkey('ctrl', 'n')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"❌ 新建演示文稿失败: {e}")
            return False
    
    def add_slide(self) -> bool:
        """添加幻灯片"""
        try:
            pyautogui.hotkey('ctrl', 'm')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"❌ 添加幻灯片失败: {e}")
            return False
    
    def type_text(self, text: str) -> bool:
        """在PowerPoint中输入文本"""
        try:
            pyautogui.typewrite(text)
            return True
        except Exception as e:
            print(f"❌ 输入文本失败: {e}")
            return False
    
    def save_presentation(self) -> bool:
        """保存演示文稿"""
        try:
            pyautogui.hotkey('ctrl', 's')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"❌ 保存演示文稿失败: {e}")
            return False
    
    def set_font_size(self, size: int) -> bool:
        """设置字号"""
        try:
            pyautogui.hotkey('ctrl', 'shift', 'p')
            time.sleep(0.5)
            pyautogui.typewrite(str(size))
            pyautogui.press('enter')
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"❌ 设置字号失败: {e}")
            return False
    
    def set_font_bold(self, bold: bool = True) -> bool:
        """设置粗体"""
        try:
            pyautogui.hotkey('ctrl', 'b')
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"❌ 设置粗体失败: {e}")
            return False
    
    def get_status(self) -> dict:
        """获取PowerPoint状态"""
        return {
            "is_open": self.is_open
        }
    
    # ========== OpenClaw 集成方法 ==========
    
    def enable_openclaw(self) -> bool:
        """启用OpenClaw集成"""
        try:
            import requests
            # 测试OpenClaw连接
            response = requests.get("http://localhost:18789/health", timeout=5)
            if response.status_code == 200:
                print("[OK] OpenClaw集成已启用")
                return True
        except Exception as e:
            print(f"[WARN] OpenClaw未运行或连接失败: {e}")
            return False
    
    def create_with_openclaw(self, slides: list, title: str = "演示文稿",
                           save_path: str = None, auto_open: bool = True) -> str:
        """
        使用OpenClaw创建PowerPoint演示文稿
        
        Args:
            slides: 幻灯片列表，如 [{"title": "标题", "content": "内容"}]
            title: 演示文稿标题
            save_path: 保存路径
            auto_open: 是否自动打开
            
        Returns:
            文件路径或None
        """
        if not self.enable_openclaw():
            print("[ERROR] OpenClaw不可用")
            return None
        
        import os
        import time
        import json
        
        if not save_path:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            file_name = f"{title}_{int(time.time())}.pptx"
            save_path = os.path.join(desktop, file_name)
        
        print(f"[CREATE] 通过OpenClaw创建PPT: {title}")
        print(f"[FILE] 保存路径: {save_path}")
        
        # 准备OpenClaw指令
        slides_json = json.dumps(slides, ensure_ascii=False, indent=2)
        instruction = f"""
使用powerpoint-pptx技能创建PowerPoint演示文稿
标题：{title}
幻灯片：{slides_json}
保存到：{save_path}
"""
        
        # 保存指令文件
        instruction_file = os.path.join(os.path.dirname(save_path), "ppt_instruction.txt")
        with open(instruction_file, "w", encoding="utf-8") as f:
            f.write(instruction)
        
        print(f"[INFO] 指令已保存: {instruction_file}")
        print("[INFO] 请在OpenClaw中执行此指令")
        
        if auto_open and os.path.exists(save_path):
            self._open_ppt_file(save_path)
        
        return save_path
    
    def _open_ppt_file(self, file_path: str) -> bool:
        """打开PPT文件"""
        try:
            if os.path.exists(file_path):
                os.startfile(file_path)
                print(f"[OK] 已打开PPT文件: {file_path}")
                self.is_open = True
                return True
            else:
                print(f"[ERROR] 文件不存在: {file_path}")
                return False
        except Exception as e:
            print(f"[ERROR] 打开文件失败: {e}")
            return False
