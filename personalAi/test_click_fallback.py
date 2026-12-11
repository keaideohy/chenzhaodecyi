# -*- coding: utf-8 -*-
"""
测试点击逻辑的备用方案
"""
import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.agent import PersonalAIAgent

async def test_click_fallback():
    """测试点击逻辑的备用方案"""
    print("="*60)
    print("测试点击逻辑的备用方案")
    print("="*60)
    
    # 创建 Agent 实例
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 测试 1: 测试坐标点击
    print("\n【测试1】测试坐标点击")
    print("-"*60)
    
    try:
        step = {
            "action": "click",
            "params": {"x": 100, "y": 100},
            "description": "点击坐标 (100, 100)"
        }
        result = await agent.deepseek._execute_step(step)
        print(f"✅ 坐标点击执行: {result.get('success')}")
        print(f"   结果: {result.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 2: 测试文字点击（应该会使用备用方案）
    print("\n【测试2】测试文字点击")
    print("-"*60)
    
    try:
        step = {
            "action": "click",
            "params": {"text": "开始"},
            "description": "点击'开始'按钮"
        }
        result = await agent.deepseek._execute_step(step)
        print(f"✅ 文字点击执行: {result.get('success')}")
        print(f"   结果: {result.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    # 测试 3: 测试默认点击
    print("\n【测试3】测试默认点击")
    print("-"*60)
    
    try:
        step = {
            "action": "click",
            "params": {},
            "description": "点击当前位置"
        }
        result = await agent.deepseek._execute_step(step)
        print(f"✅ 默认点击执行: {result.get('success')}")
        print(f"   结果: {result.get('result')}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_click_fallback())