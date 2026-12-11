# check_env.py
import sys
import platform

def check_python():
    """检查Python环境"""
    print("\n🔍 Python环境检查")
    print("-"*40)
    print(f"Python版本: {sys.version}")
    print(f"Python路径: {sys.executable}")
    print(f"系统平台: {platform.system()} {platform.release()}")
    print(f"编码: {sys.getdefaultencoding()}")

def check_modules():
    """检查已安装的模块"""
    print("\n📦 已安装模块检查")
    print("-"*40)
    
    modules = [
        "aiohttp", "dotenv", "openai",
        "pyautogui", "pynput", "pygetwindow",
        "cv2", "PIL", "pytesseract",
        "numpy", "yaml", "sklearn",
        "yt_dlp", "whisper", "torch"
    ]
    
    for module in modules:
        try:
            if module == "dotenv":
                __import__("dotenv")
            elif module == "cv2":
                __import__("cv2")
            elif module == "PIL":
                __import__("PIL")
            elif module == "sklearn":
                __import__("sklearn")
            elif module == "yt_dlp":
                __import__("yt_dlp")
            else:
                __import__(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")

if __name__ == "__main__":
    print("="*60)
    print("PersonalAI 环境检查工具")
    print("="*60)
    
    check_python()
    check_modules()
    
    print("\n" + "="*60)
    print("如需安装缺失模块：")
    print("  python install_fixed.py")
    print("="*60)