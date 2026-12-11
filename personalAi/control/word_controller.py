# -*- coding: utf-8 -*-
import time
import pyautogui
from typing import Optional, Dict, Any
import json
import os

class WordController:
    """
    Word控制器 - 管理Word应用的状态和操作
    新增OpenClaw集成功能
    """
    
    def __init__(self, mouse_keyboard):
        self.mouse = mouse_keyboard
        self.word_process = None
        self.is_open = False  # 添加状态跟踪
        self.openclaw_enabled = False
        self.openclaw_url = "http://localhost:18789"
    
    def open_word(self) -> bool:
        """打开Word"""
        try:
            # 尝试使用系统命令打开Word
            import subprocess
            import os
            
            # 查找Word可执行文件
            word_paths = [
                r"C:\Program Files\Microsoft Office\root\Office*\WINWORD.EXE",
                r"C:\Program Files (x86)\Microsoft Office\root\Office*\WINWORD.EXE",
            ]
            
            import glob
            word_exe = None
            for path in word_paths:
                matches = glob.glob(path)
                if matches:
                    word_exe = matches[0]
                    break
            
            if word_exe:
                subprocess.Popen([word_exe])
                self.is_open = True
                return True
            else:
                # 尝试使用os.startfile
                os.startfile("winword.exe")
                self.is_open = True
                return True
                
        except Exception as e:
            print(f"[ERROR] 打开Word失败: {e}")
            return False
    
    def close_word(self) -> bool:
        """关闭Word"""
        try:
            pyautogui.hotkey('alt', 'f4')
            time.sleep(1)
            self.is_open = False
            return True
        except Exception as e:
            print(f"[ERROR] 关闭Word失败: {e}")
            return False
    
    def new_document(self) -> bool:
        """新建文档"""
        try:
            pyautogui.hotkey('ctrl', 'n')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"[ERROR] 新建文档失败: {e}")
            return False
    
    def type_text(self, text: str) -> bool:
        """在Word中输入文本"""
        try:
            pyautogui.typewrite(text)
            return True
        except Exception as e:
            print(f"[ERROR] 输入文本失败: {e}")
            return False
    
    def save_document(self) -> bool:
        """保存文档"""
        try:
            pyautogui.hotkey('ctrl', 's')
            time.sleep(1)
            return True
        except Exception as e:
            print(f"[ERROR] 保存文档失败: {e}")
            return False
    
    def get_status(self) -> dict:
        """获取Word状态"""
        return {
            "is_open": self.is_open,
            "has_process": self.word_process is not None
        }
    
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
            print(f"[ERROR] 设置字号失败: {e}")
            return False
    
    def set_bold(self, bold: bool = True) -> bool:
        """设置粗体"""
        try:
            if bold:
                pyautogui.hotkey('ctrl', 'b')
            else:
                pyautogui.hotkey('ctrl', 'b')  # 切换
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"[ERROR] 设置粗体失败: {e}")
            return False
    
    def set_italic(self, italic: bool = True) -> bool:
        """设置斜体"""
        try:
            if italic:
                pyautogui.hotkey('ctrl', 'i')
            else:
                pyautogui.hotkey('ctrl', 'i')  # 切换
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"[ERROR] 设置斜体失败: {e}")
            return False
    
    def set_underline(self, underline: bool = True) -> bool:
        """设置下划线"""
        try:
            if underline:
                pyautogui.hotkey('ctrl', 'u')
            else:
                pyautogui.hotkey('ctrl', 'u')  # 切换
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"[ERROR] 设置下划线失败: {e}")
            return False
    
    def set_alignment(self, alignment: str) -> bool:
        """设置对齐方式
        alignment: 'left', 'center', 'right', 'justify'
        """
        try:
            if alignment == 'left':
                pyautogui.hotkey('ctrl', 'l')
            elif alignment == 'center':
                pyautogui.hotkey('ctrl', 'e')
            elif alignment == 'right':
                pyautogui.hotkey('ctrl', 'r')
            elif alignment == 'justify':
                pyautogui.hotkey('ctrl', 'j')
            else:
                return False
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"[ERROR] 设置对齐方式失败: {e}")
            return False
    
    # ========== OpenClaw 集成方法 ==========
    
    def enable_openclaw(self) -> bool:
        """启用OpenClaw集成"""
        try:
            import requests
            # 测试OpenClaw连接
            response = requests.get(f"{self.openclaw_url}/health", timeout=5)
            if response.status_code == 200:
                self.openclaw_enabled = True
                print("[OK] OpenClaw集成已启用")
                return True
        except Exception as e:
            print(f"[WARN] OpenClaw未运行或连接失败: {e}")
            self.openclaw_enabled = False
            return False
    
    def create_with_openclaw(self, title: str, content: str, 
                           save_path: Optional[str] = None,
                           auto_open: bool = True) -> Optional[str]:
        """
        使用OpenClaw创建Word文档
        
        Args:
            title: 文档标题
            content: 文档内容
            save_path: 保存路径（可选）
            auto_open: 是否自动打开文档
            
        Returns:
            创建的文档路径，失败返回None
        """
        if not self.openclaw_enabled:
            if not self.enable_openclaw():
                print("[ERROR] 无法使用OpenClaw，请确保OpenClaw正在运行")
                return None
        
        try:
            import requests
            
            # 如果没有指定保存路径，使用桌面
            if not save_path:
                desktop = os.path.join(os.path.expanduser("~"), "Desktop")
                file_name = f"{title}_{int(time.time())}.docx"
                save_path = os.path.join(desktop, file_name)
            
            print(f"[CREATE] 通过OpenClaw创建文档: {title}")
            print(f"[FILE] 保存路径: {save_path}")
            
            # 调用OpenClaw - 通过agent消息
            # OpenClaw使用自然语言指令调用技能
            message = f"使用word-docx技能创建Word文档，标题：{title}，内容：{content}"
            if save_path:
                message += f"，保存到：{save_path}"
            
            payload = {
                "message": message,
                "session": "main"
            }
            
            # 尝试不同的API端点
            endpoints = [
                f"{self.openclaw_url}/api/v1/agent/turn",
                f"{self.openclaw_url}/api/v1/agent",
                f"{self.openclaw_url}/api/agent"
            ]
            
            response = None
            for endpoint in endpoints:
                try:
                    print(f"[DEBUG] 尝试端点: {endpoint}")
                    response = requests.post(
                        endpoint,
                        json=payload,
                        timeout=30
                    )
                    if response.status_code != 404:
                        break
                except:
                    continue
            
            if response.status_code == 200:
                result = response.json()
                print("[OK] OpenClaw创建成功")
                
                # 检查文件是否创建
                if os.path.exists(save_path):
                    print(f"[DOC] 文档已保存: {save_path}")
                    
                    if auto_open:
                        print("[MOUSE] 自动打开文档...")
                        self._open_document_file(save_path)
                    
                    return save_path
                else:
                    print("[WARN] OpenClaw返回成功但文件未找到")
                    return None
            else:
                print(f"[ERROR] OpenClaw创建失败: {response.status_code}")
                print(f"响应: {response.text}")
                return None
                
        except Exception as e:
            print(f"[ERROR] OpenClaw调用异常: {e}")
            return None
    
    def _open_document_file(self, file_path: str) -> bool:
        """打开文档文件"""
        try:
            if os.path.exists(file_path):
                # 使用系统打开
                os.startfile(file_path)
                print(f"[OK] 已打开文档: {file_path}")
                self.is_open = True
                return True
            else:
                print(f"[ERROR] 文件不存在: {file_path}")
                return False
        except Exception as e:
            print(f"[ERROR] 打开文件失败: {e}")
            return False
    
    def edit_with_openclaw(self, file_path: str, edits: Dict[str, Any]) -> bool:
        """使用OpenClaw编辑文档"""
        if not os.path.exists(file_path):
            print(f"[ERROR] 文件不存在: {file_path}")
            return False
        
        if not self.openclaw_enabled:
            if not self.enable_openclaw():
                return False
        
        try:
            import requests
            
            print(f"[EDIT] 通过OpenClaw编辑文档: {file_path}")
            
            payload = {
                "message": f"编辑Word文档: {file_path}",
                "action": "edit_word",
                "params": {
                    "file_path": file_path,
                    "edits": edits
                }
            }
            
            response = requests.post(
                f"{self.openclaw_url}/api/v1/agent",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print("[OK] OpenClaw编辑成功")
                return True
            else:
                print(f"[ERROR] OpenClaw编辑失败: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"[ERROR] OpenClaw编辑异常: {e}")
            return False
    
    def read_with_openclaw(self, file_path: str) -> Optional[str]:
        """使用OpenClaw读取文档内容"""
        if not os.path.exists(file_path):
            return None
        
        if not self.openclaw_enabled:
            if not self.enable_openclaw():
                return None
        
        try:
            import requests
            
            print(f"[READ] 通过OpenClaw读取文档: {file_path}")
            
            payload = {
                "message": f"读取Word文档内容: {file_path}",
                "action": "read_word",
                "params": {
                    "file_path": file_path
                }
            }
            
            response = requests.post(
                f"{self.openclaw_url}/api/v1/agent",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result.get("content", "")
                print(f"[OK] 读取成功，内容长度: {len(content)} 字符")
                return content
            else:
                print(f"[ERROR] 读取失败: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"[ERROR] 读取异常: {e}")
            return None
    
    def get_openclaw_status(self) -> Dict[str, Any]:
        """获取OpenClaw集成状态"""
        return {
            "enabled": self.openclaw_enabled,
            "url": self.openclaw_url,
            "word_open": self.is_open
        }