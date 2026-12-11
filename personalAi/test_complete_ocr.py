# -*- coding: utf-8 -*-
"""
测试完整的 OCR 系统（包括备用方案）
"""
import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.agent import PersonalAIAgent

async def test_complete_ocr_system():
    """测试完整的 OCR 系统"""
    print("="*60)
    print("测试完整的 OCR 系统（包括备用方案）")
    print("="*60)
    
    # 创建 Agent 实例
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 测试 1: 测试获取屏幕文字
    print("\n【测试1】测试获取屏幕文字")
    print("-"*60)
    
    try:
        screen_text = await agent.deepseek._get_screen_text()
        if screen_text:
            print(f"✅ 成功获取屏幕文字")
            print(f"   识别到的文字长度: {len(screen_text)} 字符")
            print(f"   前100字符: {screen_text[:100]}...")
        else:
            print("⚠️ 未识别到文字（可能是因为没有文字或OCR不可用）")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试 2: 测试点击文字功能
    print("\n【测试2】测试点击文字功能")
    print("-"*60)
    
    try:
        # 测试点击 "开始" 按钮（Windows）
        clicked = await agent.deepseek._click_by_text("开始")
        print(f"点击 '开始' 按钮: {'成功' if clicked else '失败（可能找不到文字）'}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 3: 测试完整的执行流程
    print("\n【测试3】测试完整的执行流程")
    print("-"*60)
    
    try:
        # 测试获取屏幕文字的完整执行
        result = await agent.execute("获取屏幕上的文字")
        print(f"执行结果: {'成功' if result.get('success') else '失败'}")
        if result.get('success'):
            for res in result.get('results', []):
                if res.get('action') == 'get_screen_text' and res.get('data'):
                    print(f"获取到的文字长度: {len(res['data'])} 字符")
                    if res['data']:
                        print(f"前100字符: {res['data'][:100]}...")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试 4: 测试点击功能的执行流程
    print("\n【测试4】测试点击功能的执行流程")
    print("-"*60)
    
    try:
        # 测试点击文字的完整执行
        result = await agent.execute("点击'开始'按钮")
        print(f"执行结果: {'成功' if result.get('success') else '失败'}")
        print(f"执行步骤数: {result.get('steps', 0)}")
        for res in result.get('results', []):
            print(f"  - {res.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_complete_ocr_system())