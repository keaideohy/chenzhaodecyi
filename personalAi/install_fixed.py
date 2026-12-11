# install_fixed.py
import subprocess
import sys
import platform

def install_packages():
    """分批安装依赖，避免版本冲突"""
    
    print("="*60)
    print("📦 PersonalAI 依赖安装工具")
    print("="*60)
    
    # 基础包
    base_packages = [
        "pip install --upgrade pip",
        "pip install wheel setuptools"
    ]
    
    # 核心包（按顺序安装）
    package_groups = [
        # 第一组：基础网络和工具
        ["aiohttp==3.9.3", "python-dotenv==1.0.0", "requests==2.31.0"],
        
        # 第二组：AI框架
        ["openai==1.12.0", "langchain-deepseek==0.1.0", "browser-use==0.1.36"],
        
        # 第三组：控制模块
        ["pyautogui==0.9.54", "pynput==1.7.6", "pygetwindow==0.0.9", "pywin32==307"],
        
        # 第四组：视觉识别
        ["opencv-python==4.9.0.80", "pillow==10.2.0", "pytesseract==0.3.10"],
        
        # 第五组：数据处理
        ["numpy==1.26.4", "pyyaml==6.0.1", "scikit-learn==1.3.0"],
        
        # 第六组：视频学习
        ["yt-dlp==2024.4.9"],
    ]
    
    # 可选包（如果失败也不影响核心功能）
    optional_groups = [
        ["whisper==1.1.10", "torch==2.2.1"],
        ["chromadb==0.4.24", "sentence-transformers==2.2.2"],
        ["mem0==0.1.12"],
    ]
    
    # 安装基础包
    print("\n📦 安装基础工具...")
    for cmd in base_packages:
        try:
            subprocess.run(cmd.split(), check=True)
            print(f"  ✅ {cmd}")
        except:
            print(f"  ⚠️ {cmd} 可能已存在")
    
    # 安装核心包
    for i, group in enumerate(package_groups, 1):
        print(f"\n📦 安装第 {i} 组核心包...")
        for pkg in group:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", pkg], check=True)
                print(f"  ✅ {pkg}")
            except Exception as e:
                print(f"  ❌ {pkg} 安装失败: {e}")
                if i <= 3:  # 前三组是关键包
                    print("     这是关键包，请手动安装")
    
    # 安装可选包
    print("\n📦 安装可选包（可以跳过）...")
    for group in optional_groups:
        for pkg in group:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", pkg], check=True)
                print(f"  ✅ {pkg}")
            except:
                print(f"  ⚠️ {pkg} 安装失败（可选，可跳过）")
    
    print("\n" + "="*60)
    print("✅ 依赖安装完成！")
    print("="*60)
    print("\n如果某些包安装失败，可以手动安装：")
    print("  pip install <包名>")
    print("\n现在可以运行: python run.py")

if __name__ == "__main__":
    install_packages()
