# -*- coding: utf-8 -*-
"""
测试系统知识查询功能
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始测试系统知识查询功能...")

try:
    from core.agent import PersonalAIAgent
    print("✅ 成功导入 PersonalAIAgent")
    
    # 创建实例
    print("\n创建 PersonalAIAgent 实例...")
    agent = PersonalAIAgent("test_user")
    print("✅ 成功创建 PersonalAIAgent 实例")
    
    # 测试系统知识查询
    print("\n测试系统知识查询...")
    
    # 测试 "怎么打开Word"
    print("\n【测试1】怎么打开Word")
    import asyncio
    result = asyncio.run(agent.execute("怎么打开Word"))
    print(f"✅ 查询结果: {result.get('success')}")
    if result.get('success'):
        print(f"   结果:\n{result.get('result')}")
    
    # 测试 "怎么截图"
    print("\n【测试2】怎么截图")
    result = asyncio.run(agent.execute("怎么截图"))
    print(f"✅ 查询结果: {result.get('success')}")
    if result.get('success'):
        print(f"   结果:\n{result.get('result')}")
    
    print("\n✅ 所有测试完成！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()