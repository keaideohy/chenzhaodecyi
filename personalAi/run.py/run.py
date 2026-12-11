# run.py
import os
import sys
import subprocess
import platform

def check_environment():
    """检查运行环境"""
    print("🔍 检查运行环境...")
    
    # 检查Python版本
    python_version = platform.python_version()
    print(f"Python版本: {python_version}")
    
    major, minor, _ = map(int, python_version.split('.'))
    if major < 3 or (major == 3 and minor < 8):
        print("❌ 需要Python 3.8+")
        return False
    
    # 检查操作系统
    system = platform.system()
    print(f"操作系统: {system}")
    
    # 检查必要目录
    required_dirs = ["./data", "./logs", "./temp"]
    for d in required_dirs:
        if not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
            print(f"  ✅ 创建目录 {d}")
    
    # 检查.env文件
    if not os.path.exists(".env"):
        print("\n⚠️ 未找到 .env 配置文件")
        print("正在创建模板文件...")
        
        with open(".env", "w", encoding='utf-8') as f:
            f.write('''# PersonalAI 配置
# ============================================
# DeepSeek API密钥（必填）
# 获取地址: https://platform.deepseek.com/api-keys
# ============================================
DEEPSEEK_API_KEY=你的密钥

# OpenAI API密钥（可选）
# OPENAI_API_KEY=你的密钥

# 日志级别
LOG_LEVEL=INFO
''')
        print("✅ 已创建 .env 文件")
        print("\n请编辑 .env 文件，填入你的API密钥后重新运行")
        return False
    
    # 检查Tesseract（可选）
    if system == "Windows":
        tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        if not os.path.exists(tesseract_path):
            print("\n⚠️ Tesseract OCR未安装（可选）")
            print("   下载地址: https://github.com/UB-Mannheim/tesseract/wiki")
    
    return True

def main():
    print("="*70)
    print("🚀 PersonalAI 启动器")
    print("="*70)
    
    if not check_environment():
        sys.exit(1)
    
    # 检查依赖
    print("\n🔍 检查依赖...")
    try:
        import pyautogui
        import cv2
        print("✅ 核心依赖已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("\n是否现在安装？(y/n): ", end="")
        if input().strip().lower() == 'y':
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ 依赖安装完成，请重新运行")
        return
    
    # 检查 torch（可选）
    try:
        import torch
        print("✅ torch 已安装")
    except ImportError:
        print("⚠️ torch 未安装（可选）")
    
    # 启动主程序
    print("\n🚀 正在启动主程序...")
    subprocess.run([sys.executable, "main.py"])

if __name__ == "__main__":
    main()