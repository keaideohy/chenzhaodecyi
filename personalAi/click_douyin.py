#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双击桌面抖音图标
"""

import pyautogui
import time
import sys

def get_icon_position():
    """获取图标位置"""
    print("请选择抖音图标位置�?)
    print("\n桌面图标通常排列为：")
    print(" [1,1] [2,1] [3,1] [4,1]")
    print(" [1,2] [2,2] [3,2] [4,2]")
    print(" [1,3] [2,3] [3,3] [4,3]")
    
    try:
        column = int(input("请输入列�?(1-4): "))
        row = int(input("请输入行�?(1-3): "))
        
        # 验证输入
        if 1 <= column <= 4 and 1 <= row <= 3:
            return column, row
        else:
            print("输入超出范围，使用默认位�?(2,1)")
            return 2, 1
    except:
        print("输入错误，使用默认位�?(2,1)")
        return 2, 1

def calculate_coordinates(column, row):
    """计算图标坐标"""
    # 桌面图标大致布局参数（可能需要调整）
    left_margin = 50      # 左边�?    top_margin = 50       # 上边�?    icon_width = 100      # 图标宽度
    icon_height = 100     # 图标高度
    horizontal_gap = 20   # 水平间距
    vertical_gap = 20     # 垂直间距
    
    # 计算坐标（图标中心点�?    x = left_margin + (column - 1) * (icon_width + horizontal_gap) + icon_width // 2
    y = top_margin + (row - 1) * (icon_height + vertical_gap) + icon_height // 2
    
    return x, y

def click_douyin_icon():
    """双击抖音图标"""
    print("=== 双击抖音图标 ===")
    
    # 1. 获取位置
    column, row = get_icon_position()
    print(f"选择位置: 第{column}�? 第{row}�?)
    
    # 2. 计算坐标
    x, y = calculate_coordinates(column, row)
    print(f"计算坐标: ({x}, {y})")
    
    # 3. 安全确认
    print(f"\n将在5秒后双击位置 ({x}, {y})")
    print("请确�?")
    print("1. 鼠标可以自由移动")
    print("2. 抖音图标在指定位�?)
    print("3. 将鼠标移动到屏幕左上角可紧急停�?)
    
    for i in range(5, 0, -1):
        print(f"倒计�? {i}�?)
        time.sleep(1)
    
    # 4. 执行双击
    try:
        print(f"移动�?({x}, {y})...")
        pyautogui.moveTo(x, y, duration=0.5)
        
        print("双击...")
        pyautogui.doubleClick()
        
        print("�?双击完成！等待抖音启�?..")
        time.sleep(3)
        
        # 检查是否成功（简单检查）
        print("抖音应该正在启动...")
        print("如果没启动，可能需要调整位置或检查图�?)
        
        return True
        
    except pyautogui.FailSafeException:
        print("⚠️ 安全停止：鼠标移动到了屏幕左上角")
        return False
    except Exception as e:
        print(f"�?操作失败: {e}")
        return False

def alternative_method():
    """备用方法：使用系统命�?""
    print("\n=== 备用方法：使用系统命�?===")
    
    # 尝试直接运行抖音（如果知道路径）
    import os
    import subprocess
    
    # 常见的抖音安装路�?    douyin_paths = [
        r"C:\Users\%USERNAME%\Desktop\抖音.lnk",
        r"C:\Program Files\Douyin\Douyin.exe",
        r"C:\Program Files (x86)\Douyin\Douyin.exe",
    ]
    
    for path in douyin_paths:
        expanded_path = os.path.expandvars(path)
        if os.path.exists(expanded_path):
            try:
                print(f"找到抖音: {expanded_path}")
                subprocess.Popen([expanded_path])
                print("�?已启动抖�?)
                return True
            except Exception as e:
                print(f"启动失败: {e}")
    
    print("�?未找到抖音可执行文件")
    return False

def main():
    """主函�?""
    print("抖音启动助手")
    print("=" * 40)
    
    # 方法1: 双击图标
    print("\n[方法1] 双击桌面图标")
    success = click_douyin_icon()
    
    if not success:
        print("\n[方法2] 尝试备用方法")
        alternative_method()
    
    print("\n" + "=" * 40)
    print("操作完成�?)
    
    # 提供调试帮助
    print("\n调试建议:")
    print("1. 手动移动鼠标到抖音图标，记下坐标")
    print("2. 修改脚本中的坐标参数")
    print("3. 重新运行脚本")
    
    # 显示当前鼠标位置
    try:
        current_x, current_y = pyautogui.position()
        print(f"当前鼠标位置: ({current_x}, {current_y})")
    except:
        pass

if __name__ == "__main__":
    # 设置安全特�?    pyautogui.FAILSAFE = True  # 鼠标到左上角可停�?    pyautogui.PAUSE = 0.5      # 每个操作后暂�?    
    main()
