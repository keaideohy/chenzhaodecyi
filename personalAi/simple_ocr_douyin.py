#!/usr/bin/env python3
"""
简化版：使用OCR查找抖音图标
绕过Unicode问题，直接使用核心功能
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

def setup_tesseract():
    """设置Tesseract路径"""
    # 尝试多个可能的Tesseract安装路径
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'D:\Program Files\Tesseract-OCR\tesseract.exe',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            print(f"找到Tesseract: {path}")
            return True
    
    print("未找到Tesseract，尝试使用系统PATH")
    try:
        # 尝试使用系统PATH中的tesseract
        pytesseract.get_tesseract_version()
        print("Tesseract在PATH中可用")
        return True
    except:
        print("Tesseract不可用，将使用备用方案")
        return False

def capture_desktop():
    """截取桌面区域（排除任务栏）"""
    # 获取屏幕尺寸
    screen_width, screen_height = pyautogui.size()
    
    # 桌面区域（排除底部任务栏）
    desktop_region = (0, 0, screen_width, screen_height - 50)
    
    screenshot = ImageGrab.grab(bbox=desktop_region)
    return screenshot

def find_text_on_screen(screenshot, target_texts):
    """在截图中查找目标文字"""
    print("正在识别屏幕文字...")
    
    try:
        # 使用Tesseract识别
        custom_config = r'--oem 3 --psm 6 -l chi_sim+eng'
        text_data = pytesseract.image_to_data(screenshot, config=custom_config, output_type=pytesseract.Output.DICT)
        
        found_items = []
        
        # 遍历所有识别到的文字
        for i in range(len(text_data['text'])):
            text = text_data['text'][i].strip()
            conf = int(text_data['conf'][i])
            
            if text and conf > 60:  # 置信度阈值
                # 检查是否包含目标文字
                for target in target_texts:
                    if target.lower() in text.lower():
                        x = text_data['left'][i]
                        y = text_data['top'][i]
                        w = text_data['width'][i]
                        h = text_data['height'][i]
                        
                        print(f"找到 '{text}' 在 ({x}, {y}), 置信度: {conf}")
                        found_items.append({
                            'text': text,
                            'bbox': (x, y, x+w, y+h),
                            'confidence': conf
                        })
        
        return found_items
        
    except Exception as e:
        print(f"OCR识别失败: {e}")
        return []

def estimate_icon_position(text_bbox):
    """根据文字位置估计图标位置"""
    x1, y1, x2, y2 = text_bbox
    
    # 图标通常在文字上方
    text_center_x = (x1 + x2) // 2
    text_top = y1
    
    # 图标在文字上方约60像素处
    icon_y = text_top - 60
    
    # 如果图标位置超出屏幕顶部，调整
    if icon_y < 0:
        icon_y = text_top + 60  # 改为在文字下方
    
    return text_center_x, icon_y

def visual_search_for_red_icons(screenshot):
    """视觉搜索红色图标（抖音图标特征）"""
    print("视觉搜索红色图标...")
    
    # 转换为OpenCV格式
    img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # 转换到HSV颜色空间
    hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
    
    # 定义红色范围
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([160, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    
    # 创建红色掩码
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask1, mask2)
    
    # 查找轮廓
    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    red_regions = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        
        # 筛选可能的图标区域
        if 400 < area < 10000 and 0.8 < w/h < 1.2:  # 近似正方形
            center_x = x + w // 2
            center_y = y + h // 2
            
            red_regions.append({
                'center': (center_x, center_y),
                'size': (w, h),
                'area': area
            })
    
    # 按面积排序
    red_regions.sort(key=lambda x: x['area'], reverse=True)
    
    if red_regions:
        print(f"找到 {len(red_regions)} 个红色区域")
        return red_regions[0]['center']
    
    return None

def main():
    """主函数"""
    print("OCR抖音图标查找器")
    print("=" * 50)
    
    # 设置安全特性
    pyautogui.FAILSAFE = True
    
    # 设置Tesseract
    tesseract_available = setup_tesseract()
    
    if not tesseract_available:
        print("Tesseract不可用，仅使用视觉搜索")
    
    # 截取桌面
    print("\n截取桌面...")
    screenshot = capture_desktop()
    
    # 保存截图用于调试
    screenshot.save("desktop_screenshot.png")
    print("截图已保存: desktop_screenshot.png")
    
    position = None
    
    # 方法1: OCR文字识别
    if tesseract_available:
        print("\n[方法1] OCR文字识别")
        target_texts = ['抖音', 'Douyin', 'douyin']
        found_texts = find_text_on_screen(screenshot, target_texts)
        
        if found_texts:
            # 选择置信度最高的
            best = max(found_texts, key=lambda x: x['confidence'])
            position = estimate_icon_position(best['bbox'])
            print(f"通过OCR找到位置: {position}")
    
    # 方法2: 视觉搜索
    if not position:
        print("\n[方法2] 视觉搜索红色图标")
        position = visual_search_for_red_icons(screenshot)
        if position:
            print(f"通过视觉搜索找到位置: {position}")
    
    # 方法3: 手动定位
    if not position:
        print("\n[方法3] 手动定位")
        print("请将鼠标移动到抖音图标上，等待5秒...")
        time.sleep(5)
        
        x, y = pyautogui.position()
        print(f"获取到位置: ({x}, {y})")
        
        confirm = input("这是抖音图标吗？(y/n): ").lower()
        if confirm == 'y':
            position = (x, y)
    
    # 执行点击
    if position:
        x, y = position
        
        print(f"\n准备点击位置: ({x}, {y})")
        print("3秒后点击，将鼠标移动到屏幕左上角可取消...")
        
        for i in range(3, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        try:
            pyautogui.moveTo(x, y, duration=0.5)
            pyautogui.doubleClick()
            print("已双击抖音图标")
            print("等待抖音启动...")
            time.sleep(3)
        except pyautogui.FailSafeException:
            print("操作取消（安全停止）")
        except Exception as e:
            print(f"点击失败: {e}")
    else:
        print("\n未能找到抖音图标")
        print("建议:")
        print("1. 确保抖音图标在桌面上")
        print("2. 手动运行以下代码获取坐标:")
        print("""
import pyautogui
import time

print("5秒内将鼠标移动到抖音图标上...")
time.sleep(5)
x, y = pyautogui.position()
print(f"抖音图标坐标: ({x}, {y})")
""")
    
    print("\n" + "=" * 50)
    print("程序结束")

if __name__ == "__main__":
    main()