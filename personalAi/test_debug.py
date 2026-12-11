# -*- coding: utf-8 -*-
"""
调试导入问题
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始调试导入问题...")
print(f"Python path: {sys.path[:3]}")

# 测试导入
try:
    print("\n尝试导入 core.agent...")
    from core.agent import PersonalAIAgent
    print("✅ 成功导入 PersonalAIAgent")
    
    # 创建实例
    print("\n尝试创建 PersonalAIAgent 实例...")
    agent = PersonalAIAgent("test_user")
    print("✅ 成功创建 PersonalAIAgent 实例")
    
    # 测试交互式学习
    print("\n测试交互式学习...")
    result = agent._start_interactive_learning("测试任务")
    print(f"✅ 开始交互式学习: {result.get('success')}")
    print(f"   结果: {result.get('result', result.get('error'))}")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n调试完成！")