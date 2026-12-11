# 测试 pyautogui 是否正常工作
import pyautogui
import time

print("=== 测试 pyautogui ===")
print(f"PyAutoGUI 版本: {pyautogui.__version__}")
print(f"屏幕尺寸: {pyautogui.size()}")
print(f"当前鼠标位置: {pyautogui.position()}")

# 测试鼠标移动
print("\n测试鼠标移动...")
try:
    pyautogui.moveTo(100, 100, duration=0.5)
    print("✅ 鼠标移动成功")
except Exception as e:
    print(f"❌ 鼠标移动失败: {e}")

# 测试点击
print("\n测试鼠标点击...")
try:
    pyautogui.click(100, 100)
    print("✅ 鼠标点击成功")
except Exception as e:
    print(f"❌ 鼠标点击失败: {e}")

# 测试键盘输入
print("\n测试键盘输入...")
try:
    # 先打开记事本
    import os
    os.system('start notepad.exe')
    time.sleep(2)
    
    # 输入文字
    pyautogui.write('Hello, PyAutoGUI!', interval=0.1)
    print("✅ 键盘输入成功")
except Exception as e:
    print(f"❌ 键盘输入失败: {e}")

print("\n=== 测试完成 ===")