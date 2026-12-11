# -*- coding: utf-8 -*-
"""
简单测试脚本
"""
print("开始测试...")

# 测试 1: 导入核心模块
print("\n测试 1: 导入核心模块")
try:
    from core.agent import PersonalAIAgent
    print("✅ 成功导入 PersonalAIAgent")
except Exception as e:
    print(f"❌ 导入失败: {e}")

# 测试 2: 创建 Agent 实例
print("\n测试 2: 创建 Agent 实例")
try:
    agent = PersonalAIAgent("test_user")
    print("✅ 成功创建 Agent 实例")
except Exception as e:
    print(f"❌ 创建失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 3: 测试软件启动器
print("\n测试 3: 测试软件启动器")
try:
    from control.software_launcher import SoftwareLauncher
    launcher = SoftwareLauncher()
    print("✅ 成功创建 SoftwareLauncher 实例")
    
    # 测试查找记事本
    notepad_path = launcher.find_software("notepad")
    if notepad_path:
        print(f"✅ 找到记事本: {notepad_path}")
    else:
        print("❌ 未找到记事本")
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 4: 测试窗口管理器
print("\n测试 4: 测试窗口管理器")
try:
    from control.window_manager import WindowManager
    window_manager = WindowManager()
    print("✅ 成功创建 WindowManager 实例")
    
    # 测试获取活动窗口
    active_window = window_manager.get_active_window()
    if active_window:
        print(f"✅ 当前活动窗口: {active_window.get('title', '无')}")
    else:
        print("❌ 未找到活动窗口")
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成！")