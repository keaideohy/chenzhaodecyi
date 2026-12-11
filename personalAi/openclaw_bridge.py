#!/usr/bin/env python3
"""
OpenClaw桥接器 - 连接PersonalAI和OpenClaw
"""

import json
import os
import sys
import time
import requests
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

# 添加项目路径
sys.path.append(os.path.dirname(__file__))
from control.mouse_keyboard import MouseKeyboard
from control.software_launcher import SoftwareLauncher
from control.word_controller import WordController

class OpenClawCommand(Enum):
    CREATE_WORD = "create_word"
    EDIT_WORD = "edit_word"
    READ_WORD = "read_word"
    CREATE_EXCEL = "create_excel"
    CREATE_PPT = "create_ppt"

@dataclass
class OpenClawRequest:
    command: OpenClawCommand
    params: Dict[str, Any]
    callback_url: Optional[str] = None  # 回调通知URL

class OpenClawBridge:
    """OpenClaw桥接器"""
    
    def __init__(self, openclaw_url="http://localhost:18789"):
        self.openclaw_url = openclaw_url
        self.mouse = MouseKeyboard()
        self.launcher = SoftwareLauncher()
        self.word_ctrl = WordController(self.mouse)
        
        # 状态
        self.connected = False
        self.last_response = None
        
    def connect(self, timeout=10) -> bool:
        """连接到OpenClaw"""
        try:
            response = requests.get(f"{self.openclaw_url}/health", timeout=timeout)
            self.connected = response.status_code == 200
            if self.connected:
                print("✅ 成功连接到OpenClaw")
            return self.connected
        except Exception as e:
            print(f"❌ 连接OpenClaw失败: {e}")
            return False
    
    def send_command(self, request: OpenClawRequest) -> Dict[str, Any]:
        """发送命令到OpenClaw"""
        if not self.connected:
            if not self.connect():
                raise ConnectionError("无法连接到OpenClaw")
        
        payload = {
            "command": request.command.value,
            "params": request.params,
            "timestamp": time.time()
        }
        
        try:
            response = requests.post(
                f"{self.openclaw_url}/api/v1/agent",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                self.last_response = response.json()
                return self.last_response
            else:
                raise Exception(f"OpenClaw返回错误: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 发送命令失败: {e}")
            raise
    
    def create_and_open_word(self, title: str, content: str, 
                           auto_open: bool = True) -> str:
        """创建Word文档并可选打开"""
        print(f"📝 创建Word文档: {title}")
        
        # 发送创建命令
        request = OpenClawRequest(
            command=OpenClawCommand.CREATE_WORD,
            params={
                "title": title,
                "content": content,
                "format": "docx"
            }
        )
        
        try:
            result = self.send_command(request)
            file_path = result.get("file_path")
            
            if file_path and os.path.exists(file_path):
                print(f"✅ 文档创建成功: {file_path}")
                
                if auto_open:
                    print("🖱️ 使用鼠标打开文档...")
                    # 使用软件启动器打开
                    success = self.launcher.launch_with_file("word", file_path)
                    if not success:
                        # 备用方案: 使用系统打开
                        os.startfile(file_path)
                    
                    # 等待Word打开
                    time.sleep(2)
                    
                    # 可以添加更多自动化操作
                    # 如: 调整窗口位置、添加内容等
                
                return file_path
            else:
                raise Exception("未收到有效文件路径")
                
        except Exception as e:
            print(f"❌ 创建文档失败: {e}")
            # 备用方案: 使用本地Word控制器
            return self._create_word_fallback(title, content)
    
    def _create_word_fallback(self, title: str, content: str) -> str:
        """备用方案: 使用本地功能创建文档"""
        print("使用备用方案创建Word文档")
        
        # 1. 打开Word
        self.word_ctrl.open_word()
        time.sleep(2)
        
        # 2. 输入内容
        self.mouse.type_text(title)
        self.mouse.press_key('enter')
        self.mouse.type_text(content)
        
        # 3. 保存
        self.mouse.hotkey('ctrl', 's')
        time.sleep(1)
        
        # 输入文件名
        file_name = f"{title}_{int(time.time())}.docx"
        self.mouse.type_text(file_name)
        self.mouse.press_key('enter')
        
        # 返回假设的路径
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        return os.path.join(desktop, file_name)
    
    def edit_word_document(self, file_path: str, edits: Dict[str, Any]) -> bool:
        """编辑Word文档"""
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return False
        
        request = OpenClawRequest(
            command=OpenClawCommand.EDIT_WORD,
            params={
                "file_path": file_path,
                "edits": edits
            }
        )
        
        try:
            result = self.send_command(request)
            success = result.get("success", False)
            
            if success:
                print(f"✅ 文档编辑成功: {file_path}")
                # 可以重新打开查看编辑结果
                if self.launcher.launch_with_file("word", file_path):
                    time.sleep(1)
                    return True
            return False
            
        except Exception as e:
            print(f"❌ 编辑文档失败: {e}")
            return False
    
    def read_word_document(self, file_path: str) -> Optional[str]:
        """读取Word文档内容"""
        if not os.path.exists(file_path):
            return None
        
        request = OpenClawRequest(
            command=OpenClawCommand.READ_WORD,
            params={"file_path": file_path}
        )
        
        try:
            result = self.send_command(request)
            return result.get("content")
        except:
            return None

def main():
    """命令行测试"""
    import argparse
    
    parser = argparse.ArgumentParser(description="OpenClaw桥接器")
    parser.add_argument("--test", action="store_true", help="测试连接")
    parser.add_argument("--create", type=str, help="创建Word文档，指定标题")
    parser.add_argument("--content", type=str, default="测试内容", help="文档内容")
    
    args = parser.parse_args()
    
    bridge = OpenClawBridge()
    
    if args.test:
        if bridge.connect():
            print("✅ OpenClaw连接正常")
        else:
            print("❌ OpenClaw连接失败")
    
    elif args.create:
        file_path = bridge.create_and_open_word(
            title=args.create,
            content=args.content,
            auto_open=True
        )
        print(f"📄 文档路径: {file_path}")
    
    else:
        print("使用示例:")
        print("  python openclaw_bridge.py --test")
        print("  python openclaw_bridge.py --create '我的文档' --content '这是内容'")

if __name__ == "__main__":
    main()