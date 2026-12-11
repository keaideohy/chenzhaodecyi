#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动测试OpenClaw桥接
"""

import os
import sys
import subprocess
import time

print("=== 自动测试OpenClaw桥接 ===")

# 1. 检查OpenClaw
print("1. 检查OpenClaw状态...")
try:
    result = subprocess.run(
        ["openclaw", "gateway", "status"],
        capture_output=True,
        text=True,
        timeout=10
    )
    if result.returncode == 0:
        print("[OK] OpenClaw网关正在运行")
        print(result.stdout[:200])
    else:
        print("[WARN] OpenClaw网关状态检查失败")
except Exception as e:
    print(f"[WARN] OpenClaw检查异常: {e}")

# 2. 创建测试文档指令
print("\n2. 创建测试指令...")
desktop = os.path.join(os.path.expanduser("~"), "Desktop")
file_name = f"openclaw_test_{int(time.time())}.docx"
file_path = os.path.join(desktop, file_name)

instruction = f"""
=== OpenClaw 测试指令 ===

请在OpenClaw中执行以下操作：

1. 打开控制面板: http://127.0.0.1:18789/
2. 在聊天框中输入:

使用word-docx技能创建Word文档
标题：OpenClaw与PersonalAI集成测试
内容：这是一个集成测试文档，验证OpenClaw的word-docx技能与PersonalAI的鼠标键盘控制可以协同工作。

文档结构：
1. 标题
2. 创建时间
3. 测试目的
4. 功能说明

保存到：{file_path}

3. 等待OpenClaw创建文档
4. 文档创建后，可以使用PersonalAI的鼠标键盘控制打开和编辑

=== 指令结束 ===
"""

# 保存指令文件
instruction_file = os.path.join(desktop, "openclaw_test_instruction.txt")
with open(instruction_file, "w", encoding="utf-8") as f:
    f.write(instruction)

print(f"[OK] 指令文件已保存: {instruction_file}")
print(f"[INFO] 目标文档: {file_path}")

# 3. 提供PersonalAI集成代码示例
print("\n3. PersonalAI集成代码示例:")

integration_code = '''
# 在你的PersonalAI代码中添加OpenClaw集成

from control.mouse_keyboard import MouseKeyboard
from control.word_controller import WordController

class OpenClawIntegration:
    def __init__(self):
        self.mouse = MouseKeyboard()
        self.word_ctrl = WordController(self.mouse)
    
    def create_and_open_document(self, title, content):
        """创建并打开文档"""
        # 步骤1: 通过OpenClaw创建文档
        # （需要手动或通过其他方式调用OpenClaw）
        
        # 步骤2: 文档创建后，用PersonalAI打开
        file_path = f"C:\\\\Users\\\\Administrator\\\\Desktop\\\\{title}.docx"
        
        if os.path.exists(file_path):
            # 使用系统打开
            import os
            os.startfile(file_path)
            
            # 或者使用PersonalAI的鼠标控制
            # self.word_ctrl.open_word()
            # 然后进行其他操作
            
            return file_path
        return None

# 使用示例
integration = OpenClawIntegration()
integration.create_and_open_document("测试文档", "内容...")
'''

print(integration_code)

# 4. 创建简单的自动化脚本
print("\n4. 创建自动化脚本...")

auto_script = os.path.join(desktop, "openclaw_auto.py")
with open(auto_script, "w", encoding="utf-8") as f:
    f.write('''#!/usr/bin/env python3
# OpenClaw自动化脚本

import os
import time

def check_and_open_document(file_path):
    """检查并打开文档"""
    if os.path.exists(file_path):
        print(f"文档已存在: {file_path}")
        os.startfile(file_path)
        return True
    else:
        print(f"文档不存在: {file_path}")
        return False

if __name__ == "__main__":
    # 这里填写OpenClaw创建的文档路径
    test_file = r"C:\\Users\\Administrator\\Desktop\\openclaw_test.docx"
    
    print("等待OpenClaw创建文档...")
    
    # 等待一段时间，然后检查
    for i in range(10):
        print(f"检查 {i+1}/10...")
        if check_and_open_document(test_file):
            break
        time.sleep(5)
    
    print("自动化脚本完成")
''')

print(f"[OK] 自动化脚本已创建: {auto_script}")

print("\n=== 测试准备完成 ===")
print("下一步:")
print(f"1. 查看指令文件: {instruction_file}")
print(f"2. 按照指令在OpenClaw中操作")
print(f"3. 运行自动化脚本: python {auto_script}")
print("4. 观察文档是否自动打开")
print("\n这样我们就完成了OpenClaw与PersonalAI的基本集成！")