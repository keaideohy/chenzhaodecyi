# 直接测试鼠标键盘控制
from control.mouse_keyboard import MouseKeyboard
import time

print("=== 直接测试鼠标键盘控制 ===")

# 初始化鼠标键盘控制器
mouse = MouseKeyboard()

# 测试鼠标移动
print("\n1. 测试鼠标移动:")
try:
    mouse.move_to(100, 100, duration=0.5)
    print("成功: 鼠标移动成功")
except Exception as e:
    print(f"失败: 鼠标移动失败: {e}")

# 测试点击
print("\n2. 测试鼠标点击:")
try:
    success = mouse.click(100, 100)
    print(f"点击结果: {success}")
except Exception as e:
    print(f"失败: 点击失败: {e}")

# 测试键盘输入
print("\n3. 测试键盘输入:")
try:
    # 打开记事本
    import os
    os.system('start notepad.exe')
    time.sleep(2)
    
    # 输入文字
    success = mouse.type_text('Hello, Direct Test!')
    print(f"输入结果: {success}")
    
except Exception as e:
    print(f"失败: 输入失败: {e}")

# 测试快捷键
print("\n4. 测试快捷键:")
try:
    success = mouse.hotkey('ctrl', 's')
    print(f"快捷键结果: {success}")
except Exception as e:
    print(f"失败: 快捷键失败: {e}")

print("\n=== 测试完成 ===")