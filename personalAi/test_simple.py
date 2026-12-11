# -*- coding: utf-8 -*-
"""
简单测试脚本
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*60)
print("🚀 简单测试")
print("="*60)

# 测试1: 导入系统知识查询
print("\n1. 测试系统知识查询...")
try:
    from knowledge.system_guide import SystemOperationGuide
    guide = SystemOperationGuide()
    result = guide.get_comprehensive_guide("怎么打开Word")
    
    print(f"✅ 查询成功: {result['task']}")
    print(f"   方法数: {len(result.get('methods', []))}")
    
    for method in result.get('methods', []):
        print(f"   - {method['method']}")
    
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()

# 测试2: 导入系统知识库
print("\n2. 测试系统知识库...")
try:
    from knowledge.system_knowledge import WindowsKnowledge
    cmd = WindowsKnowledge.get_launch_command("Word")
    print(f"✅ Word启动命令: {cmd}")
    
    shortcut = WindowsKnowledge.get_shortcut("复制")
    print(f"✅ 复制快捷键: {shortcut}")
    
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: 导入交互式学习器
print("\n3. 测试交互式学习器...")
try:
    from learning.interactive_learner import InteractiveLearner
    print("✅ 成功导入 InteractiveLearner")
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("✅ 测试完成！")
print("="*60)