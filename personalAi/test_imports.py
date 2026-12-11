# -*- coding: utf-8 -*-
import sys
import traceback

print("开始检查导入错误...")

try:
    print("1. 导入 main...")
    from main import main
    print("✅ main 导入成功")
except Exception as e:
    print(f"❌ main 导入失败: {e}")
    traceback.print_exc()

try:
    print("2. 导入 core.agent...")
    from core.agent import PersonalAIAgent
    print("✅ core.agent 导入成功")
except Exception as e:
    print(f"❌ core.agent 导入失败: {e}")
    traceback.print_exc()

try:
    print("3. 导入 core.api_manager...")
    from core.api_manager import APIManager
    print("✅ core.api_manager 导入成功")
except Exception as e:
    print(f"❌ core.api_manager 导入失败: {e}")
    traceback.print_exc()

try:
    print("4. 导入 control.mouse_keyboard...")
    from control.mouse_keyboard import MouseKeyboard
    print("✅ control.mouse_keyboard 导入成功")
except Exception as e:
    print(f"❌ control.mouse_keyboard 导入失败: {e}")
    traceback.print_exc()

try:
    print("5. 导入 control.software_launcher...")
    from control.software_launcher import SoftwareLauncher
    print("✅ control.software_launcher 导入成功")
except Exception as e:
    print(f"❌ control.software_launcher 导入失败: {e}")
    traceback.print_exc()

try:
    print("6. 导入 control.window_manager...")
    from control.window_manager import WindowManager
    print("✅ control.window_manager 导入成功")
except Exception as e:
    print(f"❌ control.window_manager 导入失败: {e}")
    traceback.print_exc()

try:
    print("7. 导入 vision.element_recognizer...")
    from vision.element_recognizer import ElementRecognizer
    print("✅ vision.element_recognizer 导入成功")
except Exception as e:
    print(f"❌ vision.element_recognizer 导入失败: {e}")
    traceback.print_exc()

try:
    print("8. 导入 vision.ocr_engine...")
    from vision.ocr_engine import OCREngine
    print("✅ vision.ocr_engine 导入成功")
except Exception as e:
    print(f"❌ vision.ocr_engine 导入失败: {e}")
    traceback.print_exc()

try:
    print("9. 导入 utils.logger...")
    from utils.logger import Logger
    print("✅ utils.logger 导入成功")
except Exception as e:
    print(f"❌ utils.logger 导入失败: {e}")
    traceback.print_exc()

try:
    print("10. 导入 utils.config...")
    from utils.config import Config
    print("✅ utils.config 导入成功")
except Exception as e:
    print(f"❌ utils.config 导入失败: {e}")
    traceback.print_exc()

try:
    print("11. 导入 utils.screenshot...")
    from utils.screenshot import ScreenshotTool
    print("✅ utils.screenshot 导入成功")
except Exception as e:
    print(f"❌ utils.screenshot 导入失败: {e}")
    traceback.print_exc()

print("\n导入检查完成")
