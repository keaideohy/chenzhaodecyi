#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用OCR识别并点击抖音图标
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

import pyautogui
import time
from PIL import ImageGrab, Image
import pytesseract
import cv2
import numpy as np

# 设置Tesseract路径（根据你的安装位置调整）
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def capture_screen(region=None):
    """截取屏幕"""
    screenshot = ImageGrab.grab(bbox=region)
    return screenshot

def find_douyin_by_ocr(screenshot):
    """使用OCR查找抖音图标"""
    print("使用OCR识别屏幕文字...")
    
    # 转换为OpenCV格式
    img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # 方法1: 直接使用Tesseract识别
    try:
        # 配置Tesseract参数（中文+英文）
        custom_config = r'--oem 3 --psm 6 -l chi_sim+eng'
        text = pytesseract.image_to_string(screenshot, config=custom_config)
        
        print(f"识别到的文字:\n{text}")
        
        # 查找"抖音"关键词
        if '抖音' in text or 'Douyin' in text.lower():
            print("找到'抖音'文字")
            
            # 获取文字位置
            data = pytesseract.image_to_data(screenshot, config=custom_config, output_type=pytesseract.Output.DICT)
            
            for i in range(len(data['text'])):
                if '抖音' in data['text'][i] or 'douyin' in data['text'][i].lower():
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    
                    # 计算图标中心位置（图标通常在文字上方）
                    icon_x = x + w // 2
                    icon_y = y - 50  # 图标在文字上方约50像素
                    
                    print(f"找到抖音位置: 文字在({x}, {y})，图标大约在({icon_x}, {icon_y})")
                    return icon_x, icon_y
                    
    except Exception as e:
        print(f"Tesseract OCR失败: {e}")
    
    return None

def find_douyin_by_color(screenshot):
    """通过颜色特征查找抖音图标"""
    print("通过颜色特征查找抖音图标...")
    
    # 抖音图标特征：红色为主色
    img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # 转换到HSV颜色空间
    hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
    
    # 定义红色范围（抖音图标的主色）
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([160, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    
    # 创建红色掩码
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask1, mask2)
    
    # 查找红色区域
    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # 筛选可能的图标区域（大小适中）
    icon_contours = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        
        # 图标通常有一定大小
        if 500 < area < 10000:  # 图标面积在500-10000像素之间
            icon_contours.append({
                'contour': contour,
                'bbox': (x, y, w, h),
                'center': (x + w//2, y + h//2),
                'area': area
            })
    
    if icon_contours:
        # 按面积排序，取最大的几个
        icon_contours.sort(key=lambda x: x['area'], reverse=True)
        
        print(f"找到{len(icon_contours)}个可能的图标区域")
        
        # 返回最大的红色区域
        for i, icon in enumerate(icon_contours[:3]):  # 检查前3个
            x, y, w, h = icon['bbox']
            center_x, center_y = icon['center']
            
            print(f"候选{i+1}: 位置({center_x}, {center_y}), 大小{w}x{h}, 面积{icon['area']}")
            
            # 检查区域是否在桌面图标区域（通常在上半部分）
            if center_y < 600:  # 桌面图标通常在上半屏
                print(f"选择候选{i+1}作为抖音图标")
                return center_x, center_y
    
    return None

def find_douyin_by_template(screenshot):
    """使用模板匹配查找抖音图标"""
    print("尝试模板匹配...")
    
    # 这里需要抖音图标的模板图片
    # 由于我们没有模板，跳过这个方法
    print("需要抖音图标模板图片，跳过模板匹配")
    return None

def smart_find_douyin():
    """智能查找抖音图标"""
    print("=== 智能查找抖音图标 ===")
    
    # 截取整个屏幕
    print("截取屏幕...")
    screenshot = capture_screen()
    
    # 方法1: OCR文字识别
    print("\n[方法1] OCR文字识别")
    position = find_douyin_by_ocr(screenshot)
    if position:
        return position
    
    # 方法2: 颜色特征
    print("\n[方法2] 颜色特征识别")
    position = find_douyin_by_color(screenshot)
    if position:
        return position
    
    # 方法3: 模板匹配（需要模板图片）
    print("\n[方法3] 模板匹配")
    position = find_douyin_by_template(screenshot)
    if position:
        return position
    
    print("\n[WARN] 所有方法都未能找到抖音图标")
    return None

def click_position(x, y, confidence=0):
    """点击指定位置"""
    print(f"\n=== 点击位置 ({x}, {y}) ===")
    print(f"置信度: {confidence}")
    
    if confidence < 0.3:
        print("置信度过低，需要确认")
        confirm = input(f"是否点击位置 ({x}, {y})？(y/n): ").lower()
        if confirm != 'y':
            print("取消点击")
            return False
    
    print("3秒后点击...")
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        pyautogui.moveTo(x, y, duration=0.5)
        pyautogui.doubleClick()
        print("[OK] 已双击")
        return True
    except Exception as e:
        print(f"[ERROR] 点击失败: {e}")
        return False

def manual_fallback():
    """手动备用方案"""
    print("\n=== 手动定位 ===")
    print("请将鼠标移动到抖音图标上，等待5秒...")
    time.sleep(5)
    
    x, y = pyautogui.position()
    print(f"获取到位置: ({x}, {y})")
    
    confirm = input("这是抖音图标吗？(y/n): ").lower()
    if confirm == 'y':
        return x, y
    else:
        return None

def main():
    """主函数"""
    print("OCR智能抖音图标查找器")
    print("=" * 60)
    
    # 设置安全特性
    pyautogui.FAILSAFE = True
    
    # 尝试自动查找
    position = smart_find_douyin()
    
    if position:
        x, y = position
        click_position(x, y, confidence=0.5)
    else:
        print("\n自动查找失败，使用手动定位")
        position = manual_fallback()
        
        if position:
            x, y = position
            click_position(x, y, confidence=1.0)
        else:
            print("定位取消")
    
    print("\n" + "=" * 60)
    print("程序结束")

if __name__ == "__main__":
    main()