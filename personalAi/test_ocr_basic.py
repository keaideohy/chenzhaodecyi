# -*- coding: utf-8 -*-
"""
简单测试屏幕文字识别功能
"""
print("开始测试屏幕文字识别功能...")

# 测试 1: 导入 OCR 相关模块
print("\n测试 1: 导入 OCR 相关模块")
try:
    from vision.ocr_engine import OCREngine
    from utils.screenshot import ScreenshotTool
    print("✅ 成功导入 OCR 相关模块")
except Exception as e:
    print(f"❌ 导入失败: {e}")

# 测试 2: 测试截图功能
print("\n测试 2: 测试截图功能")
try:
    from utils.screenshot import ScreenshotTool
    screenshot = ScreenshotTool()
    img = screenshot.capture_full()
    print(f"✅ 成功截图，图片大小: {img.size}")
except Exception as e:
    print(f"❌ 截图失败: {e}")

# 测试 3: 测试 OCR 引擎
print("\n测试 3: 测试 OCR 引擎")
try:
    from vision.ocr_engine import OCREngine
    from utils.screenshot import ScreenshotTool
    
    # 截图
    screenshot = ScreenshotTool()
    img = screenshot.capture_full()
    
    # OCR 识别
    ocr = OCREngine()
    results = ocr.recognize_text(img)
    
    # 提取文字
    texts = [r['text'] for r in results if r.get('text')]
    print(f"✅ OCR 识别成功，识别到 {len(texts)} 段文字")
    if texts:
        print(f"前3段文字:")
        for i, text in enumerate(texts[:3]):
            print(f"  {i+1}. {text}")
except Exception as e:
    print(f"❌ OCR 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成！")