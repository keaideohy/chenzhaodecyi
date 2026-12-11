# -*- coding: utf-8 -*-
"""
测试 OCR 引擎的备用方案
"""
print("开始测试 OCR 引擎...")

# 测试 1: 导入 OCR 引擎
print("\n测试 1: 导入 OCR 引擎")
try:
    from vision.ocr_engine import OCREngine
    print("✅ 成功导入 OCREngine")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 2: 初始化 OCR 引擎
print("\n测试 2: 初始化 OCR 引擎")
try:
    ocr = OCREngine()
    print(f"✅ 成功初始化 OCREngine")
    print(f"   Tesseract 可用: {ocr.tesseract_available}")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 3: 测试识别方法
print("\n测试 3: 测试识别方法")
try:
    from PIL import Image
    # 创建一个简单的测试图像
    img = Image.new('RGB', (200, 100), color='white')
    
    # 测试 recognize_text 方法
    ocr = OCREngine()
    results = ocr.recognize_text(img)
    print(f"✅ 识别方法执行成功")
    print(f"   识别结果数量: {len(results)}")
    
    # 测试 get_all_text 方法
    all_text = ocr.get_all_text(img)
    print(f"✅ get_all_text 方法执行成功")
    print(f"   识别到的文字: {repr(all_text)}")
    
    # 测试 find_text 方法
    found = ocr.find_text("测试", img)
    print(f"✅ find_text 方法执行成功")
    print(f"   找到文字: {found}")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成！")