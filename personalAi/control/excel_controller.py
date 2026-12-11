# -*- coding: utf-8 -*-
import time
import pyautogui
from typing import Optional

class ExcelController:
    """
    Excel控制器 - 管理Excel应用的状态和操作
    """
    
    def __init__(self, mouse_keyboard):
        self.mouse = mouse_keyboard
        self.is_open = False
    
    def open_excel(self) -> bool:
        """打开Excel"""
        try:
            import subprocess
            import os
            import glob
            
            # 查找Excel可执行文件
            excel_paths = [
                r"C:\Program Files\Microsoft Office\root\Office*\EXCEL.EXE",
                r"C:\Program Files (x86)\Microsoft Office\root\Office*\EXCEL.EXE",
            ]
            
            excel_exe = None
            for path in excel_paths:
                matches = glob.glob(path)
                if matches:
                    excel_exe = matches[0]
                    break
            
            if excel_exe:
                subprocess.Popen([excel_exe])
                self.is_open = True
                return True
            else:
                # 尝试使用os.startfile
                os.startfile("excel.exe")
                self.is_open = True
                return True
                
        except Exception as e:
            print(f"❌ 打开Excel失败: {e}")
            return False
    
    def close_excel(self) -> bool:
        """关闭Excel"""
        try:
            pyautogui.hotkey('alt', 'f4')
            time.sleep(1)
            self.is_open = False
            return True
        except Exception as e:
            print(f"❌ 关闭Excel失败: {e}")
            return False
    
    def new_workbook(self) -> bool:
        """新建工作簿"""
        try:
            pyautogui.hotkey('ctrl', 'n')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"❌ 新建工作簿失败: {e}")
            return False
    
    def type_text(self, text: str) -> bool:
        """在Excel中输入文本"""
        try:
            pyautogui.typewrite(text)
            return True
        except Exception as e:
            print(f"❌ 输入文本失败: {e}")
            return False
    
    def save_workbook(self) -> bool:
        """保存工作簿"""
        try:
            pyautogui.hotkey('ctrl', 's')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"❌ 保存工作簿失败: {e}")
            return False
    
    def select_cell(self, cell: str) -> bool:
        """选择单元格"""
        try:
            pyautogui.hotkey('ctrl', 'g')
            time.sleep(0.5)
            pyautogui.typewrite(cell)
            pyautogui.press('enter')
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"❌ 选择单元格失败: {e}")
            return False
    
    def enter_formula(self, formula: str) -> bool:
        """输入公式"""
        try:
            pyautogui.typewrite('=')
            pyautogui.typewrite(formula)
            pyautogui.press('enter')
            return True
        except Exception as e:
            print(f"❌ 输入公式失败: {e}")
            return False
    
    def get_status(self) -> dict:
        """获取Excel状态"""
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
    
    def create_with_openclaw(self, data: dict, title: str = "Excel数据",
                           save_path: str = None, auto_open: bool = True) -> str:
        """
        使用OpenClaw创建Excel文件
        
        Args:
            data: 数据字典，如 {"Sheet1": [["A", "B"], [1, 2]]}
            title: 文件标题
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
        
        if not save_path:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            file_name = f"{title}_{int(time.time())}.xlsx"
            save_path = os.path.join(desktop, file_name)
        
        print(f"[CREATE] 通过OpenClaw创建Excel: {title}")
        print(f"[FILE] 保存路径: {save_path}")
        
        # 准备OpenClaw指令
        instruction = f"""
使用excel-xlsx技能创建Excel文件
标题：{title}
数据：{data}
保存到：{save_path}
"""
        
        # 保存指令文件
        instruction_file = os.path.join(os.path.dirname(save_path), "excel_instruction.txt")
        with open(instruction_file, "w", encoding="utf-8") as f:
            f.write(instruction)
        
        print(f"[INFO] 指令已保存: {instruction_file}")
        print("[INFO] 请在OpenClaw中执行此指令")
        
        if auto_open and os.path.exists(save_path):
            self._open_excel_file(save_path)
        
        return save_path
    
    def _open_excel_file(self, file_path: str) -> bool:
        """打开Excel文件"""
        try:
            if os.path.exists(file_path):
                os.startfile(file_path)
                print(f"[OK] 已打开Excel文件: {file_path}")
                self.is_open = True
                return True
            else:
                print(f"[ERROR] 文件不存在: {file_path}")
                return False
        except Exception as e:
            print(f"[ERROR] 打开文件失败: {e}")
            return False
