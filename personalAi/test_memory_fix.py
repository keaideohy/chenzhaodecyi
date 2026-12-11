# -*- coding: utf-8 -*-
import sys
import traceback

print("开始测试 memory.py 修复...")

try:
    from core.memory import MemorySystem
    
    # 创建 MemorySystem 实例
    memory = MemorySystem("test_user")
    print("✅ MemorySystem 创建成功")
    
    # 测试 remember_workflow_preference 方法
    print("\n测试 remember_workflow_preference 方法...")
    memory.remember_workflow_preference("word_style", "simple")
    print("✅ 工作流偏好保存成功")
    
    # 测试 get_preference 方法
    print("\n测试 get_preference 方法...")
    pref = memory.get_preference("workflow_word_style")
    print(f"✅ 偏好获取成功: {pref}")
    
    # 测试 get_all_habits 方法
    print("\n测试 get_all_habits 方法...")
    habits = memory.get_all_habits()
    print(f"✅ get_all_habits 方法调用成功，返回 {len(habits)} 个习惯")
    
    print("\n✅ 所有测试通过！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    traceback.print_exc()
