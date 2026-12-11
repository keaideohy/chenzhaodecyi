# -*- coding: utf-8 -*-
"""
最小化测试脚本
"""
print("开始最小化测试...")

# 测试 1: 测试导入
print("\n测试 1: 测试导入")
try:
    import sys
    import os
    
    # 添加项目根目录到 Python 路径
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    
    from core.deepseek_driver import DeepSeekDriver
    print("✅ 成功导入 DeepSeekDriver")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 2: 测试类定义
print("\n测试 2: 测试类定义")
try:
    from core.deepseek_driver import DeepSeekDriver
    print(f"✅ DeepSeekDriver 类存在: {DeepSeekDriver is not None}")
    
    # 检查类方法
    methods = [
        'execute',
        '_execute_step',
        '_get_screen_text',
        '_get_selected_text',
        '_copy_to_clipboard',
        '_paste_from_clipboard',
        '_click_by_text'
    ]
    
    for method in methods:
        if hasattr(DeepSeekDriver, method):
            print(f"✅ 方法 {method} 存在")
        else:
            print(f"❌ 方法 {method} 不存在")
            
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成！")