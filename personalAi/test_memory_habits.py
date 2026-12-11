# -*- coding: utf-8 -*-
import sys
import traceback

print("开始测试 get_all_habits 方法...")

try:
    from core.memory import MemorySystem
    
    # 创建 MemorySystem 实例
    memory = MemorySystem("test_user")
    print("✅ MemorySystem 创建成功")
    
    # 测试 get_all_habits 方法
    print("\n测试 get_all_habits 方法...")
    habits = memory.get_all_habits()
    print(f"✅ get_all_habits 方法调用成功，返回 {len(habits)} 个习惯")
    
    # 测试添加习惯
    print("\n测试添加习惯...")
    memory.remember_habit("测试上下文", {"action": "测试动作"})
    print("✅ 习惯添加成功")
    
    # 再次测试 get_all_habits 方法
    habits = memory.get_all_habits()
    print(f"✅ get_all_habits 方法调用成功，返回 {len(habits)} 个习惯")
    
    # 打印习惯详情
    if habits:
        print("\n习惯详情:")
        for i, habit in enumerate(habits):
            print(f"  {i+1}. 上下文: {habit['context']}")
            print(f"     动作: {habit['action']}")
            print(f"     频率: {habit['frequency']}")
            print(f"     最后使用: {habit['last_used']}")
            print(f"     创建时间: {habit['created_at']}")
    
    print("\n✅ 所有测试通过！")

except Exception as e:
    print(f"❌ 测试失败: {e}")
    traceback.print_exc()
