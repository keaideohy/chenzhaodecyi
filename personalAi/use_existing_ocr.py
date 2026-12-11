#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用PersonalAI现有的OCR功能查找抖音图标
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

print("=== 使用PersonalAI OCR功能 ===")

try:
    # 导入PersonalAI的OCR引擎
    from vision.ocr_engine import OCREngine
    from vision.screen_parser import ScreenParser
    import pyautogui
    from PIL import ImageGrab
    import time
    
    print("[OK] 成功导入OCR模块")
    
except ImportError as e:
    print(f"[ERROR] 导入失败: {e}")
    print("请确保在PersonalAI项目目录中运行")
    sys.exit(1)

def test_ocr_engine():
    """测试OCR引擎"""
    print("\n1. 测试OCR引擎...")
    ocr = OCREngine()
    
    if not ocr.tesseract_available:
        print("[WARN] Tesseract OCR不可用，使用备用方案")
        # 可以尝试其他方法
        return None
    
    print("[OK] OCR引擎就绪")
    return ocr

def test_screen_parser():
    """测试屏幕解析器"""
    print("\n2. 测试屏幕解析器...")
    try:
        parser = ScreenParser()
        print("[OK] 屏幕解析器就绪")
        return parser
    except Exception as e:
        print(f"[WARN] 屏幕解析器初始化失败: {e}")
        return None

def find_douyin_with_ocr(ocr):
    """使用OCR查找抖音"""
    print("\n3. 截屏并识别文字...")
    
    # 截取屏幕
    screenshot = ImageGrab.grab()
    
    # 识别文字
    print("正在识别屏幕文字...")
    try:
        # 使用OCR引擎识别
        results = ocr.recognize_text(screenshot)
        
        print(f"识别到 {len(results)} 个文字区域")
        
        # 查找包含"抖音"的区域
        douyin_regions = []
        for result in results:
            text = result.get('text', '').strip()
            if text and ('抖音' in text or 'douyin' in text.lower()):
                print(f"找到'抖音'文字: '{text}'")
                print(f"  位置: {result.get('bbox')}")
                print(f"  置信度: {result.get('confidence', 0)}")
                
                douyin_regions.append(result)
        
        if douyin_regions:
            # 选择置信度最高的
            best = max(douyin_regions, key=lambda x: x.get('confidence', 0))
            bbox = best['bbox']
            
            # 计算图标位置（图标在文字上方）
            x_center = (bbox[0] + bbox[2]) // 2
            y_icon = bbox[1] - 60  # 图标在文字上方约60像素
            
            print(f"\n[OK] 找到抖音，文字区域: {bbox}")
            print(f"      图标估计位置: ({x_center}, {y_icon})")
            
            return x_center, y_icon
        else:
            print("[WARN] 未识别到'抖音'文字")
            return None
            
    except Exception as e:
        print(f"[ERROR] OCR识别失败: {e}")
        return None

def find_douyin_with_parser(parser):
    """使用屏幕解析器查找抖音"""
    if not parser:
        return None
    
    print("\n4. 使用屏幕解析器分析屏幕...")
    
    try:
        # 解析屏幕元素
        elements = parser.parse_screen()
        
        print(f"解析到 {len(elements)} 个屏幕元素")
        
        # 查找可能的图标元素
        icon_candidates = []
        for elem in elements:
            elem_type = elem.get('type', '')
            text = elem.get('text', '')
            bbox = elem.get('bbox', [])
            
            # 检查是否可能是图标
            if elem_type == 'button' or ('icon' in elem_type.lower()):
                if text and ('抖音' in text or 'douyin' in text.lower()):
                    print(f"找到抖音图标元素: {text}")
                    icon_candidates.append(elem)
        
        if icon_candidates:
            # 选择最可能的图标
            best = icon_candidates[0]
            bbox = best['bbox']
            x_center = (bbox[0] + bbox[2]) // 2
            y_center = (bbox[1] + bbox[3]) // 2
            
            print(f"[OK] 找到抖音图标，位置: ({x_center}, {y_center})")
            return x_center, y_center
        else:
            print("[WARN] 未找到抖音图标元素")
            return None
            
    except Exception as e:
        print(f"[ERROR] 屏幕解析失败: {e}")
        return None

def click_douyin(x, y):
    """点击抖音图标"""
    print(f"\n5. 点击抖音图标 ({x}, {y})")
    
    # 安全确认
    print("5秒后点击，将鼠标移动到屏幕左上角可取消...")
    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        pyautogui.moveTo(x, y, duration=0.5)
        pyautogui.doubleClick()
        print("[OK] 已双击抖音图标")
        print("等待抖音启动...")
        time.sleep(3)
        return True
    except pyautogui.FailSafeException:
        print("[WARN] 操作取消（安全停止）")
        return False
    except Exception as e:
        print(f"[ERROR] 点击失败: {e}")
        return False

def manual_find_douyin():
    """手动查找抖音"""
    print("\n6. 自动查找失败，使用手动定位...")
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
    print("PersonalAI OCR抖音查找器")
    print("=" * 60)
    
    # 初始化
    ocr = test_ocr_engine()
    parser = test_screen_parser()
    
    position = None
    
    # 方法1: 使用OCR引擎
    if ocr and ocr.tesseract_available:
        position = find_douyin_with_ocr(ocr)
    
    # 方法2: 使用屏幕解析器
    if not position and parser:
        position = find_douyin_with_parser(parser)
    
    # 方法3: 手动定位
    if not position:
        position = manual_find_douyin()
    
    # 点击图标
    if position:
        x, y = position
        click_douyin(x, y)
    else:
        print("\n[ERROR] 未能找到抖音图标")
        print("可能原因:")
        print("1. 抖音图标不在桌面上")
        print("2. OCR识别失败")
        print("3. 图标被其他窗口遮挡")
    
    print("\n" + "=" * 60)
    print("程序结束")

if __name__ == "__main__":
    main()