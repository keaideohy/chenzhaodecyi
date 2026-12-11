#!/usr/bin/env python3
# 简单版本：双击抖音图标

import pyautogui
import time

print("抖音图标双击程序")
print("=" * 40)

# 设置安全特性
pyautogui.FAILSAFE = True  # 鼠标移动到左上角可紧急停止

# 抖音图标常见位置（需要你根据实际情况调整）
# 假设抖音在桌面第2列第1行
column = 2  # 第2列
row = 1     # 第1行

# 计算坐标（桌面图标大致布局）
left_margin = 50    # 左边距
top_margin = 50     # 上边距
icon_size = 100     # 图标大小
spacing = 20        # 图标间距

# 计算中心点坐标
x = left_margin + (column - 1) * (icon_size + spacing) + icon_size // 2
y = top_margin + (row - 1) * (icon_size + spacing) + icon_size // 2

print(f"抖音图标预设位置: 第{column}列, 第{row}行")
print(f"目标坐标: ({x}, {y})")
print("\n注意: 如果抖音图标不在这个位置，请修改脚本中的column和row值")

# 倒计时
print("\n5秒后开始执行，将鼠标移动到屏幕左上角可取消...")
for i in range(5, 0, -1):
    print(f"{i}...")
    time.sleep(1)

try:
    # 移动到图标位置
    print(f"移动到 ({x}, {y})")
    pyautogui.moveTo(x, y, duration=0.5)
    
    # 双击
    print("双击抖音图标")
    pyautogui.doubleClick()
    
    print("[OK] 操作完成！抖音应该正在启动...")
    time.sleep(2)
    
except Exception as e:
    print(f"[ERROR] 操作失败: {e}")

print("\n" + "=" * 40)
print("如果抖音没有启动，可能是位置不对。")
print("请手动将鼠标移动到抖音图标上，然后运行以下代码查看坐标:")

print("""
import pyautogui
import time

# 将鼠标移动到抖音图标上，等待5秒
print("5秒内将鼠标移动到抖音图标上...")
time.sleep(5)

# 获取当前位置
x, y = pyautogui.position()
print(f"抖音图标坐标: ({x}, {y})")

# 保存坐标到文件
with open("douyin_position.txt", "w") as f:
    f.write(f"{x},{y}")
""")

print("\n然后修改脚本中的x,y坐标重新运行。")