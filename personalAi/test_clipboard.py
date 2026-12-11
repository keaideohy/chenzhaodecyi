# -*- coding: utf-8 -*-
"""
测试剪贴板功能
"""
import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.agent import PersonalAIAgent

async def test_clipboard():
    """测试剪贴板功能"""
    print("="*60)
    print("测试剪贴板功能")
    print("="*60)
    
    # 创建 Agent 实例
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 测试 1: 复制到剪贴板
    print("\n【测试1】复制到剪贴板")
    print("-"*60)
    
    try:
        test_text = "这是测试文本"
        await agent.deepseek._copy_to_clipboard(test_text)
        print(f"✅ 已复制文字到剪贴板: {test_text}")
        
        # 验证是否复制成功
        import pyperclip
        clipboard_content = pyperclip.paste()
        if clipboard_content == test_text:
            print(f"✅ 剪贴板内容验证成功: {clipboard_content}")
        else:
            print(f"⚠️ 剪贴板内容不匹配: {clipboard_content}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 2: 获取选中文字
    print("\n【测试2】获取选中文字")
    print("-"*60)
    print("请先选中一些文字，然后按回车继续...")
    input()
    
    try:
        selected = await agent.deepseek._get_selected_text()
        if selected:
            print(f"✅ 获取选中文字: {selected}")
        else:
            print("⚠️ 未获取到选中文字")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 3: 粘贴功能
    print("\n【测试3】粘贴功能")
    print("-"*60)
    print("请将光标放在一个文本框中，然后按回车继续...")
    input()
    
    try:
        await agent.deepseek._paste_from_clipboard()
        print("✅ 已执行粘贴操作")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_clipboard())