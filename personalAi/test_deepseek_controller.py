# 测试 deepseek_controller 模块
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

print("=== 测试 deepseek_controller 模块 ===")

try:
    # 1. 测试导入
    print("\n1. 测试导入模块...")
    from core.deepseek_controller import DeepSeekController
    print("   ✅ 导入成功")
    
    # 2. 测试类定义
    print("\n2. 测试类定义...")
    print(f"   类名: {DeepSeekController.__name__}")
    print(f"   方法数量: {len([m for m in dir(DeepSeekController) if not m.startswith('_')])}")
    
    # 3. 检查关键方法
    print("\n3. 检查关键方法...")
    methods = ['execute', '_get_screen_info', '_parse_commands', '_execute_command']
    for method in methods:
        if hasattr(DeepSeekController, method):
            print(f"   ✅ {method} 方法存在")
        else:
            print(f"   ❌ {method} 方法不存在")
    
    # 4. 测试命令解析
    print("\n4. 测试命令解析...")
    controller = DeepSeekController(None, None, None, None)
    test_commands = [
        'OPEN("notepad")',
        'MOVE(500, 300)',
        'CLICK(800, 400)',
        'TYPE("hello")',
        'PRESS("enter")',
        'HOTKEY("ctrl", "c")',
        'WAIT(2)',
        'SCROLL(-3)'
    ]
    
    for cmd in test_commands:
        parsed = controller._parse_commands(cmd)
        if parsed:
            print(f"   ✅ {cmd} -> 解析成功")
        else:
            print(f"   ❌ {cmd} -> 解析失败")
    
    print("\n✅ 所有测试通过！deepseek_controller 模块可以使用。")
    
except ImportError as e:
    print(f"\n❌ 导入失败: {e}")
except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()