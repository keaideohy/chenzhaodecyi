# -*- coding: utf-8 -*-
import sys
import traceback

print("开始检查运行时错误...")

try:
    print("1. 创建 Config 实例...")
    from utils.config import Config
    config = Config()
    print("✅ Config 创建成功")
except Exception as e:
    print(f"❌ Config 创建失败: {e}")
    traceback.print_exc()

try:
    print("2. 创建 Logger 实例...")
    from utils.logger import Logger
    logger = Logger("Test")
    print("✅ Logger 创建成功")
except Exception as e:
    print(f"❌ Logger 创建失败: {e}")
    traceback.print_exc()

try:
    print("3. 创建 APIManager 实例...")
    from core.api_manager import APIManager
    api_manager = APIManager()
    print("✅ APIManager 创建成功")
except Exception as e:
    print(f"❌ APIManager 创建失败: {e}")
    traceback.print_exc()

try:
    print("4. 创建 MemorySystem 实例...")
    from core.memory import MemorySystem
    memory = MemorySystem("test_user")
    print("✅ MemorySystem 创建成功")
except Exception as e:
    print(f"❌ MemorySystem 创建失败: {e}")
    traceback.print_exc()

try:
    print("5. 创建 LearningEngine 实例...")
    from core.memory import MemorySystem
    from core.learning import LearningEngine
    memory_system = MemorySystem("test_user")
    learning_engine = LearningEngine(memory_system)
    print("✅ LearningEngine 创建成功")
except Exception as e:
    print(f"❌ LearningEngine 创建失败: {e}")
    traceback.print_exc()

try:
    print("6. 创建 MouseKeyboard 实例...")
    from control.mouse_keyboard import MouseKeyboard
    mouse = MouseKeyboard()
    print("✅ MouseKeyboard 创建成功")
except Exception as e:
    print(f"❌ MouseKeyboard 创建失败: {e}")
    traceback.print_exc()

try:
    print("7. 创建 SoftwareLauncher 实例...")
    from control.software_launcher import SoftwareLauncher
    launcher = SoftwareLauncher()
    print("✅ SoftwareLauncher 创建成功")
except Exception as e:
    print(f"❌ SoftwareLauncher 创建失败: {e}")
    traceback.print_exc()

try:
    print("8. 创建 WindowManager 实例...")
    from control.window_manager import WindowManager
    window_manager = WindowManager()
    print("✅ WindowManager 创建成功")
except Exception as e:
    print(f"❌ WindowManager 创建失败: {e}")
    traceback.print_exc()

try:
    print("9. 创建 ElementRecognizer 实例...")
    from vision.element_recognizer import ElementRecognizer
    element_recognizer = ElementRecognizer()
    print("✅ ElementRecognizer 创建成功")
except Exception as e:
    print(f"❌ ElementRecognizer 创建失败: {e}")
    traceback.print_exc()

try:
    print("10. 创建 OCREngine 实例...")
    from vision.ocr_engine import OCREngine
    ocr_engine = OCREngine()
    print("✅ OCREngine 创建成功")
except Exception as e:
    print(f"❌ OCREngine 创建失败: {e}")
    traceback.print_exc()

try:
    print("11. 创建 ScreenshotTool 实例...")
    from utils.screenshot import ScreenshotTool
    screenshot = ScreenshotTool()
    print("✅ ScreenshotTool 创建成功")
except Exception as e:
    print(f"❌ ScreenshotTool 创建失败: {e}")
    traceback.print_exc()

try:
    print("12. 创建 PersonalAIAgent 实例...")
    from core.agent import PersonalAIAgent
    agent = PersonalAIAgent("test_user")
    print("✅ PersonalAIAgent 创建成功")
except Exception as e:
    print(f"❌ PersonalAIAgent 创建失败: {e}")
    traceback.print_exc()

try:
    print("13. 创建 PersonalAI 实例...")
    from main import PersonalAI
    ai = PersonalAI("test_user")
    print("✅ PersonalAI 创建成功")
except Exception as e:
    print(f"❌ PersonalAI 创建失败: {e}")
    traceback.print_exc()

print("\n运行时检查完成")
