#!/usr/bin/env python3
"""
测试OpenClaw集成
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from control.mouse_keyboard import MouseKeyboard
from control.word_controller import WordController

def test_basic_integration():
    """测试基本集成"""
    print("=" * 50)
    print(">>> 测试OpenClaw集成")
    print("=" * 50)
    
    # 初始�?    mouse = MouseKeyboard()
    word_ctrl = WordController(mouse)
    
    # 测试1: 检查OpenClaw连接
    print("\n1. 测试OpenClaw连接...")
    if word_ctrl.enable_openclaw():
        print("�?OpenClaw连接成功")
    else:
        print("�?OpenClaw连接失败，请确保OpenClaw正在运行")
        print("   运行命令: openclaw gateway start")
        return False
    
    # 测试2: 获取状�?    print("\n2. 获取OpenClaw状�?..")
    status = word_ctrl.get_openclaw_status()
    print(f"   状�? {status}")
    
    # 测试3: 创建文档
    print("\n3. 测试创建文档...")
    test_title = "OpenClaw集成测试文档"
    test_content = """这是一个通过OpenClaw集成创建的测试文档�?
功能测试�?1. 标题和段�?2. 列表项目
3. 基本格式

创建时间�?026�?�?8�?创建工具：PersonalAI + OpenClaw集成"""
    
    file_path = word_ctrl.create_with_openclaw(
        title=test_title,
        content=test_content,
        auto_open=True  # 自动打开文档
    )
    
    if file_path and os.path.exists(file_path):
        print(f"�?文档创建成功: {file_path}")
        
        # 测试4: 读取文档
        print("\n4. 测试读取文档...")
        content = word_ctrl.read_with_openclaw(file_path)
        if content:
            print(f"�?读取成功，内容预�?")
            print("-" * 40)
            print(content[:200] + "..." if len(content) > 200 else content)
            print("-" * 40)
        else:
            print("⚠️ 读取失败（可能是OpenClaw技能限制）")
        
        # 测试5: 编辑文档
        print("\n5. 测试编辑文档...")
        edits = {
            "add_section": "## 编辑测试\n这是通过OpenClaw编辑添加的内容�?,
            "append_summary": "\n\n---\n文档创建和编辑测试完成�?
        }
        
        if word_ctrl.edit_with_openclaw(file_path, edits):
            print("�?编辑命令发送成�?)
        else:
            print("⚠️ 编辑失败（可能是OpenClaw技能限制）")
        
        return True
    else:
        print("�?文档创建失败")
        return False

def test_fallback_functionality():
    """测试备用功能（当OpenClaw不可用时�?""
    print("\n" + "=" * 50)
    print(">>> 测试备用功能")
    print("=" * 50)
    
    mouse = MouseKeyboard()
    word_ctrl = WordController(mouse)
    
    print("1. 测试传统Word控制...")
    
    # 打开Word
    if word_ctrl.open_word():
        print("�?Word打开成功")
        import time
        time.sleep(2)
        
        # 新建文档
        if word_ctrl.new_document():
            print("�?新建文档成功")
            time.sleep(1)
            
            # 输入文本
            if word_ctrl.type_text("备用功能测试文档"):
                print("�?输入文本成功")
                time.sleep(1)
                
                # 保存
                if word_ctrl.save_document():
                    print("�?保存成功")
                    time.sleep(1)
                    
                    # 关闭Word
                    if word_ctrl.close_word():
                        print("�?Word关闭成功")
                        return True
    
    print("�?备用功能测试失败")
    return False

def main():
    """主测试函�?""
    print(">>> PersonalAI OpenClaw集成测试")
    print("请确�?")
    print("1. OpenClaw正在运行 (openclaw gateway status)")
    print("2. 已安装requests�?(pip install requests)")
    print()
    
    try:
        import requests
    except ImportError:
        print("�?缺少requests库，请安�?")
        print("   pip install requests")
        return
    
    # 测试集成
    success = test_basic_integration()
    
    if not success:
        print("\n⚠️ OpenClaw集成测试失败，尝试备用功�?..")
        test_fallback_functionality()
    
    print("\n" + "=" * 50)
    print("测试完成!")
    print("=" * 50)
    
    # 提供使用示例
    print("\n📚 使用示例:")
    print("""
# 在你的代码中使用:
from control.mouse_keyboard import MouseKeyboard
from control.word_controller import WordController

mouse = MouseKeyboard()
word_ctrl = WordController(mouse)

# 启用OpenClaw
word_ctrl.enable_openclaw()

# 创建文档
file_path = word_ctrl.create_with_openclaw(
    title="我的文档",
    content="文档内容...",
    auto_open=True
)

# 读取文档
content = word_ctrl.read_with_openclaw(file_path)

# 编辑文档
word_ctrl.edit_with_openclaw(file_path, {
    "add_text": "新增内容"
})
    """)

if __name__ == "__main__":
    main()
