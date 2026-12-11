#!/usr/bin/env python3
"""
全自动OCR抖音图标查找和点击
"""

import pyautogui
import time
from PIL import ImageGrab, Image
import pytesseract
import cv2
import numpy as np
import os

# 设置Tesseract路径
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def auto_find_douyin():
    """自动查找抖音图标"""
    print("开始自动查找抖音图标...")
    
    # 截取桌面
    screen_width, screen_height = pyautogui.size()
    desktop_region = (0, 0, screen_width, screen_height - 50)
    screenshot = ImageGrab.grab(bbox=desktop_region)
    
    # 方法1: OCR识别"抖音"文字
    print("尝试OCR识别...")
    try:
        custom_config = r'--oem 3 --psm 6 -l chi_sim+eng'
        text_data = pytesseract.image_to_data(screenshot, config=custom_config, output_type=pytesseract.Output.DICT)
        
        for i in range(len(text_data['text'])):
            text = text_data['text'][i].strip()
            if text and ('抖音' in text or 'Douyin' in text.lower()):
                x = text_data['left'][i]
                y = text_data['top'][i]
                w = text_data['width'][i]
                h = text_data['height'][i]
                
                # 图标在文字上方
                icon_x = x + w // 2
                icon_y = y - 60
                
                print(f"通过OCR找到抖音，位置: ({icon_x}, {icon_y})")
                return icon_x, icon_y
    except Exception as e:
        print(f"OCR识别失败: {e}")
    
    # 方法2: 视觉搜索红色图标
    print("尝试视觉搜索...")
    img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
    
    # 红色范围
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([160, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask1, mask2)
    
    # 查找轮廓
    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    red_icons = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        
        # 筛选图标大小的红色区域
        if 400 < area < 10000:
            center_x = x + w // 2
            center_y = y + h // 2
            red_icons.append((center_x, center_y, area))
    
    if red_icons:
        # 选择最大的红色区域
        red_icons.sort(key=lambda x: x[2], reverse=True)
        icon_x, icon_y, area = red_icons[0]
        print(f"通过视觉搜索找到红色图标，位置: ({icon_x}, {icon_y}), 面积: {area}")
        return icon_x, icon_y
    
    # 方法3: 使用常见桌面图标位置
    print("使用常见图标位置...")
    
    # 桌面图标常见位置（第2列第1行）
    common_positions = [
        (220, 100),   # 第2列第1行
        (100, 100),   # 第1列第1行  
        (340, 100),   # 第3列第1行
        (220, 220),   # 第2列第2行
    ]
    
    # 返回第一个常见位置
    icon_x, icon_y = common_positions[0]
    print(f"使用常见位置: ({icon_x}, {icon_y})")
    return icon_x, icon_y

def click_position(x, y):
    """点击指定位置"""
    print(f"\n准备点击位置: ({x}, {y})")
    
    # 安全等待
    print("3秒后点击，将鼠标移动到屏幕左上角可紧急停止...")
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        pyautogui.moveTo(x, y, duration=0.5)
        pyautogui.doubleClick()
        print("已双击！抖音应该正在启动...")
        time.sleep(2)
        return True
    except pyautogui.FailSafeException:
        print("操作取消（安全停止）")
        return False
    except Exception as e:
        print(f"点击失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("全自动抖音图标点击器")
    print("=" * 50)
    
    # 设置安全特性
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.5
    
    # 自动查找抖音图标
    position = auto_find_douyin()
    
    if position:
        x, y = position
        click_position(x, y)
    else:
        print("未能找到抖音图标")
    
    print("\n" + "=" * 50)
    print("程序执行完成")
    
    # 提供调试信息
    print("\n调试信息:")
    print("1. 如果抖音没有启动，可能是位置不对")
    print("2. 可以手动运行以下代码获取正确坐标:")
    print("""
import pyautogui
import time

print("5秒内将鼠标移动到抖音图标上...")
time.sleep(5)
x, y = pyautogui.position()
print(f"正确坐标: ({x}, {y})")

# 保存坐标
with open("douyin_correct.txt", "w") as f:
    f.write(f"{x},{y}")
""")

if __name__ == "__main__":
    main()