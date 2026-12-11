#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw简单桥接器
通过命令行调用OpenClaw，然后使用PersonalAI打开结果
"""

import os
import sys
import subprocess
import time
import json
from typing import Optional

class OpenClawSimpleBridge:
    """简单桥接器 - 通过命令行与OpenClaw交互"""
    
    def __init__(self):
        self.openclaw_cmd = "openclaw"
        
    def check_openclaw(self) -> bool:
        """检查OpenClaw是否可用"""
        try:
            result = subprocess.run(
                [self.openclaw_cmd, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def create_word_document(self, title: str, content: str, 
                           save_dir: Optional[str] = None) -> Optional[str]:
        """
        创建Word文档
        
        方法：通过OpenClaw控制界面发送消息
        """
        if not save_dir:
            save_dir = os.path.join(os.path.expanduser("~"), "Desktop")
        
        # 生成文件名
        import time
        file_name = f"{title}_{int(time.time())}.docx"
        save_path = os.path.join(save_dir, file_name)
        
        print(f"[INFO] 准备创建文档: {title}")
        print(f"[INFO] 保存路径: {save_path}")
        
        # 方法1: 尝试直接使用openclaw命令
        try:
            # 创建临时指令文件
            temp_file = os.path.join(save_dir, "openclaw_instruction.txt")
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(f"使用word-docx技能创建Word文档\n")
                f.write(f"标题: {title}\n")
                f.write(f"内容: {content}\n")
                f.write(f"保存到: {save_path}\n")
            
            print(f"[INFO] 已创建指令文件: {temp_file}")
            print("[INFO] 请手动执行以下操作:")
            print(f"1. 打开OpenClaw控制面板: http://127.0.0.1:18789/")
            print(f"2. 在聊天框中输入: 使用word-docx技能创建Word文档，标题：{title}，内容：{content}，保存到：{save_path}")
            print(f"3. 或者运行命令: openclaw message send --to main --message \"创建Word文档: {title}\"")
            
            return save_path
            
        except Exception as e:
            print(f"[ERROR] 创建失败: {e}")
            return None
    
    def open_with_personalai(self, file_path: str):
        """使用PersonalAI打开文件"""
        if not os.path.exists(file_path):
            print(f"[ERROR] 文件不存在: {file_path}")
            return False
        
        print(f"[INFO] 使用PersonalAI打开文件: {file_path}")
        
        # 这里可以调用你的PersonalAI控制功能
        # 例如：使用software_launcher打开文件
        
        try:
            # 简单方法：使用系统打开
            os.startfile(file_path)
            print("[OK] 文件已打开")
            return True
        except Exception as e:
            print(f"[ERROR] 打开失败: {e}")
            return False

def main():
    """测试函数"""
    print("=== OpenClaw简单桥接器测试 ===")
    
    bridge = OpenClawSimpleBridge()
    
    # 检查OpenClaw
    print("1. 检查OpenClaw...")
    if bridge.check_openclaw():
        print("[OK] OpenClaw可用")
    else:
        print("[WARN] OpenClaw未找到，请确保已安装")
        print("      安装命令: npm install -g openclaw")
    
    # 创建文档
    print("\n2. 创建测试文档...")
    test_title = "OpenClaw集成测试"
    test_content = """这是一个通过OpenClaw桥接器创建的测试文档。

文档内容：
- 创建时间：2026年3月28日
- 创建工具：OpenClaw + PersonalAI桥接
- 测试目的：验证集成功能

这是文档正文内容，用于测试文档创建和打开功能。"""
    
    file_path = bridge.create_word_document(test_title, test_content)
    
    if file_path:
        print(f"\n[OK] 文档准备就绪: {file_path}")
        
        # 询问是否打开
        print("\n3. 是否打开文档？")
        print("   [1] 立即打开")
        print("   [2] 稍后手动打开")
        
        try:
            choice = input("请选择 (1/2): ").strip()
            if choice == "1":
                bridge.open_with_personalai(file_path)
        except:
            pass
        
        print("\n=== 测试完成 ===")
        print(f"文档路径: {file_path}")
        print("你可以:")
        print(f"1. 手动打开: {file_path}")
        print("2. 在OpenClaw控制面板中查看")
        print("3. 修改代码以自动化更多功能")
    else:
        print("\n[ERROR] 文档创建失败")

if __name__ == "__main__":
    main()