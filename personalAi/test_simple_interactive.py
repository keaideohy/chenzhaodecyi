# -*- coding: utf-8 -*-
"""
简单测试交互式学习
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始简单测试交互式学习...")

try:
    from core.agent import PersonalAIAgent
    print("✅ 成功导入 PersonalAIAgent")
    
    # 创建实例
    print("\n创建 PersonalAIAgent 实例...")
    agent = PersonalAIAgent("test_user")
    print("✅ 成功创建 PersonalAIAgent 实例")
    
    # 测试开始交互式学习
    print("\n测试开始交互式学习...")
    result = agent._start_interactive_learning("测试任务")
    print(f"✅ 开始交互式学习: {result.get('success')}")
    print(f"   结果: {result.get('result', result.get('error'))}")
    
    # 测试结束交互式学习
    print("\n测试结束交互式学习...")
    result = agent._stop_interactive_learning()
    print(f"✅ 结束交互式学习: {result.get('success')}")
    print(f"   结果: {result.get('result', result.get('error'))}")
    
    # 测试查看学到的任务
    print("\n测试查看学到的任务...")
    result = agent._show_learned_tasks()
    print(f"✅ 查看学到的任务: {result.get('success')}")
    if result.get('success'):
        print(f"   结果: {result.get('result', result.get('error'))}")
    
    print("\n✅ 所有测试完成！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()