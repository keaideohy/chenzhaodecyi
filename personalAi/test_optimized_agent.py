# -*- coding: utf-8 -*-
"""
测试优化后的代理
"""
import sys
import os
import asyncio

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*60)
print("🚀 测试优化后的代理")
print("="*60)

# 测试导入
print("\n1. 测试导入模块...")
try:
    from core.agent import PersonalAIAgent
    print("✅ 成功导入 PersonalAIAgent")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试初始化
print("\n2. 测试初始化代理...")
try:
    agent = PersonalAIAgent("test_user")
    print("✅ 成功初始化代理")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试帮助命令
print("\n3. 测试帮助命令...")
try:
    result = agent._show_help()
    if result.get('success'):
        print("✅ 帮助命令执行成功")
    else:
        print(f"❌ 帮助命令执行失败: {result.get('error')}")
except Exception as e:
    print(f"❌ 帮助命令执行出错: {e}")
    import traceback
    traceback.print_exc()

# 测试状态命令
print("\n4. 测试状态命令...")
try:
    result = agent._show_status()
    if result.get('success'):
        print("✅ 状态命令执行成功")
    else:
        print(f"❌ 状态命令执行失败: {result.get('error')}")
except Exception as e:
    print(f"❌ 状态命令执行出错: {e}")
    import traceback
    traceback.print_exc()

# 测试系统知识查询
print("\n5. 测试系统知识查询...")
try:
    from knowledge.system_guide import SystemOperationGuide
    guide = SystemOperationGuide()
    result = guide.get_comprehensive_guide("怎么打开Word")
    if result.get('task'):
        print(f"✅ 系统知识查询成功: {result['task']}")
    else:
        print(f"❌ 系统知识查询失败")
except Exception as e:
    print(f"❌ 系统知识查询出错: {e}")
    import traceback
    traceback.print_exc()

# 测试交互式学习
print("\n6. 测试交互式学习...")
try:
    result = agent._start_interactive_learning("打开Word写总结")
    if result.get('success'):
        print(f"✅ 交互式学习启动成功")
    else:
        print(f"❌ 交互式学习启动失败: {result.get('error')}")
except Exception as e:
    print(f"❌ 交互式学习出错: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("✅ 所有测试完成！")
print("="*60)