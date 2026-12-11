# test_all.py
import time
from core.agent import PersonalAIAgent
from control.mouse_keyboard import MouseKeyboard
from control.software_launcher import SoftwareLauncher
from control.window_manager import WindowManager
from vision.screen_parser import ScreenParser
from vision.element_recognizer import ElementRecognizer
from vision.ocr_engine import OCREngine
from utils.screenshot import ScreenshotTool

def test_control_modules():
    """测试控制模块"""
    print("\n" + "="*50)
    print("测试控制模块")
    print("="*50)
    
    mouse = MouseKeyboard()
    launcher = SoftwareLauncher()
    window = WindowManager()
    
    # 测试软件查找
    print("\n1. 测试软件查找:")
    for soft in ["notepad", "calc", "chrome"]:
        path = launcher.find_software(soft)
        if path:
            print(f"  ✅ 找到 {soft}: {path}")
        else:
            print(f"  ❌ 找不到 {soft}")
    
    # 测试鼠标
    print("\n2. 测试鼠标控制:")
    screen_width, screen_height = mouse.get_screen_size()
    print(f"  屏幕尺寸: {screen_width} x {screen_height}")
    
    mouse.move_to(screen_width//2, screen_height//2)
    print(f"  当前位置: {mouse.get_position()}")
    
    # 测试窗口
    print("\n3. 测试窗口管理:")
    windows = window.list_windows()
    print(f"  当前窗口数: {len(windows)}")
    for w in windows[:3]:  # 只显示前3个
        print(f"  - {w['title']}")

def test_vision_modules():
    """测试视觉模块"""
    print("\n" + "="*50)
    print("测试视觉模块")
    print("="*50)
    
    screenshot = ScreenshotTool()
    parser = ScreenParser()
    recognizer = ElementRecognizer()
    ocr = OCREngine()
    
    # 测试截图
    print("\n1. 测试截图:")
    img = screenshot.capture_full()
    path = screenshot.save_screenshot(img, "test")
    print(f"  ✅ 截图已保存: {path}")
    
    # 测试屏幕解析
    print("\n2. 测试屏幕解析:")
    elements = parser.parse_screen()
    print(f"  识别到 {len(elements)} 个元素")
    
    # 测试OCR
    print("\n3. 测试OCR:")
    text_elements = ocr.recognize_text(img)
    print(f"  识别到 {len(text_elements)} 段文字")
    for t in text_elements[:3]:
        print(f"  - {t['text']}")

def test_agent():
    """测试AI代理"""
    print("\n" + "="*50)
    print("测试AI代理")
    print("="*50)
    
    agent = PersonalAIAgent("test_user")
    
    # 测试简单命令
    commands = [
        "状态",
        "帮助",
    ]
    
    for cmd in commands:
        print(f"\n执行: {cmd}")
        import asyncio
        result = asyncio.run(agent.execute(cmd))
        print(f"结果: {result}")

if __name__ == "__main__":
    print("选择测试模式:")
    print("1. 测试控制模块")
    print("2. 测试视觉模块")
    print("3. 测试AI代理")
    print("4. 全部测试")
    
    choice = input("请选择 (1-4): ").strip()
    
    if choice == '1':
        test_control_modules()
    elif choice == '2':
        test_vision_modules()
    elif choice == '3':
        test_agent()
    elif choice == '4':
        test_control_modules()
        test_vision_modules()
        test_agent()




