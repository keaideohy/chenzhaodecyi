# -*- coding: utf-8 -*-
"""
测试所有功能
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*60)
print("🚀 测试所有功能")
print("="*60)

# 测试1: 系统知识查询
print("\n1. 系统知识查询")
try:
    from knowledge.system_guide import SystemOperationGuide
    guide = SystemOperationGuide()
    result = guide.get_comprehensive_guide("怎么打开Word")
    print(f"✅ 查询成功: {result['task']}")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试2: 系统知识库
print("\n2. 系统知识库")
try:
    from knowledge.system_knowledge import WindowsKnowledge
    cmd = WindowsKnowledge.get_launch_command("Word")
    print(f"✅ Word启动命令: {cmd}")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试3: 交互式学习器
print("\n3. 交互式学习器")
try:
    from learning.interactive_learner import InteractiveLearner
    print("✅ 成功导入")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试4: DeepSeek驱动
print("\n4. DeepSeek驱动")
try:
    from core.deepseek_driver import DeepSeekDriver
    print("✅ 成功导入")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试5: 代理
print("\n5. PersonalAIAgent")
try:
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    print("✅ 成功初始化")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试6: 帮助信息
print("\n6. 帮助信息")
try:
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    result = agent._show_help()
    print(f"✅ 帮助信息显示成功")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试7: 状态信息
print("\n7. 状态信息")
try:
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    result = agent._show_status()
    print(f"✅ 状态信息显示成功")
except Exception as e:
    print(f"❌ 失败: {e}")

# 测试8: 交互式学习
print("\n8. 交互式学习")
try:
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    result = agent._start_interactive_learning("打开Word写总结")
    print(f"✅ 交互式学习启动成功")
except Exception as e:
    print(f"❌ 失败: {e}")

print("\n" + "="*60)
print("✅ 所有功能测试完成！")
print("="*60)