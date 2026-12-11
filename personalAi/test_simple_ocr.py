# -*- coding: utf-8 -*-
"""
测试简单的文字区域检测
"""
print("开始测试简单的文字区域检测...")

# 测试 1: 导入简单的文字区域检测
print("\n测试 1: 导入简单的文字区域检测")
try:
    from vision.simple_ocr import detect_text_regions
    print("✅ 成功导入 detect_text_regions")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 2: 测试文字区域检测
print("\n测试 2: 测试文字区域检测")
try:
    from PIL import Image, ImageDraw, ImageFont
    
    # 创建一个包含文字的测试图像
    img = Image.new('RGB', (800, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    # 尝试绘制一些文字
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    draw.text((100, 100), "Hello World", fill='black', font=font)
    draw.text((100, 200), "Test Text", fill='black', font=font)
    draw.text((100, 300), "Simple OCR", fill='black', font=font)
    
    # 保存测试图像
    img.save("test_image.png")
    print("✅ 创建测试图像: test_image.png")
    
    # 检测文字区域
    from vision.simple_ocr import detect_text_regions
    regions = detect_text_regions(img)
    print(f"✅ 检测到 {len(regions)} 个可能的文字区域")
    
    # 在图像上绘制检测到的区域
    draw = ImageDraw.Draw(img)
    for i, region in enumerate(regions):
        bbox = region["bbox"]
        draw.rectangle(bbox, outline='red', width=2)
        center = region["center"]
        draw.ellipse([center[0]-5, center[1]-5, center[0]+5, center[1]+5], fill='red')
        print(f"   区域{i+1}: {bbox}, 中心: {center}")
    
    # 保存结果图像
    img.save("test_image_with_regions.png")
    print("✅ 保存检测结果: test_image_with_regions.png")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 3: 测试与 OCREngine 的集成
print("\n测试 3: 测试与 OCREngine 的集成")
try:
    from vision.ocr_engine import OCREngine
    from PIL import Image
    
    # 创建一个简单的测试图像
    img = Image.new('RGB', (400, 300), color='white')
    
    # 初始化 OCR 引擎
    ocr = OCREngine()
    print(f"✅ OCR 引擎初始化成功")
    print(f"   Tesseract 可用: {ocr.tesseract_available}")
    
    # 测试识别
    results = ocr.recognize_text(img)
    print(f"✅ 识别方法执行成功")
    print(f"   识别结果数量: {len(results)}")
    
    if results:
        for i, r in enumerate(results):
            print(f"   结果{i+1}: bbox={r['bbox']}, center={r['center']}, text={repr(r['text'])}")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成！")