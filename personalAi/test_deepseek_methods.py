# -*- coding: utf-8 -*-
"""
简单测试脚本
"""
print("开始测试...")

# 测试 1: 导入核心模块
print("\n测试 1: 导入核心模块")
try:
    from core.deepseek_driver import DeepSeekDriver
    print("✅ 成功导入 DeepSeekDriver")
except Exception as e:
    print(f"❌ 导入失败: {e}")

# 测试 2: 测试 Agent 初始化
print("\n测试 2: 测试 Agent 初始化")
try:
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    print("✅ 成功创建 Agent 实例")
    print(f"✅ DeepSeek 驱动初始化: {hasattr(agent, 'deepseek')}")
except Exception as e:
    print(f"❌ 创建失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 3: 测试新增的方法
print("\n测试 3: 测试新增的方法")
try:
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    
    # 检查是否有新增的方法
    methods = [
        '_get_screen_text',
        '_get_selected_text',
        '_copy_to_clipboard',
        '_paste_from_clipboard',
        '_click_by_text'
    ]
    
    for method in methods:
        if hasattr(agent.deepseek, method):
            print(f"✅ 方法 {method} 存在")
        else:
            print(f"❌ 方法 {method} 不存在")
            
except Exception as e:
    print(f"❌ 测试失败: {e}")

print("\n测试完成！")