# install.py - VS2022安装脚本
import os
import sys
import subplatform
import subprocess

def main():
    print("="*60)
    print("📦 PersonalAI 安装程序 (Visual Studio 2022)")
    print("="*60)
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 检查Python版本
    print("\n🔍 检查Python环境...")
    py_version = sys.version_info
    print(f"Python版本: {py_version.major}.{py_version.minor}.{py_version.micro}")
    
    if py_version.major < 3 or (py_version.major == 3 and py_version.minor < 8):
        print("❌ 需要Python 3.8或更高版本")
        print("请从 python.org 下载安装Python 3.8+")
        return
    print("✅ Python版本符合要求")
    
    # 安装依赖
    print("\n📦 安装Python依赖包...")
    req_file = os.path.join(current_dir, "requirements.txt")
    
    try:
        # 升级pip
        print("  - 升级pip...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        
        # 安装依赖
        print("  - 安装项目依赖...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", req_file], 
                      check=True)
        print("✅ 依赖安装完成")
    except subprocess.CalledProcessError as e:
        print(f"❌ 安装失败: {e}")
        return
    except Exception as e:
        print(f"❌ 错误: {e}")
        return
    
    # 创建项目目录结构
    print("\n📁 创建项目目录...")
    
    directories = [
        "data",
        "data/default",
        "data/default/memory",
        "data/software_profiles",
        "logs",
        "temp",
        "core",
        "vision",
        "control",
        "learning",
        "knowledge",
        "utils"
    ]
    
    for dir_name in directories:
        dir_path = os.path.join(current_dir, dir_name)
        os.makedirs(dir_path, exist_ok=True)
        print(f"  ✅ {dir_name}/")
    
    # 创建__init__.py文件
    print("\n📄 创建模块文件...")
    init_dirs = ["core", "vision", "control", "learning", "knowledge", "utils"]
    for dir_name in init_dirs:
        init_file = os.path.join(current_dir, dir_name, "__init__.py")
        if not os.path.exists(init_file):
            with open(init_file, "w") as f:
                f.write("# PersonalAI module\n")
            print(f"  ✅ {dir_name}/__init__.py")
    
    # 创建.env文件
    env_file = os.path.join(current_dir, ".env")
    if not os.path.exists(env_file):
        with open(env_file, "w", encoding='utf-8') as f:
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
        print("  ✅ .env (配置文件)")
    
    print("\n" + "="*60)
    print("✅ PersonalAI 安装完成！")
    print("="*60)
    print("\n下一步：")
    print("1. 在Visual Studio 2022中打开解决方案")
    print("2. 编辑 .env 文件，填入你的DeepSeek API密钥")
    print("3. 按 F5 启动调试")
    print("\n或者在命令行中运行：")
    print("   python run.py")
    print("\n有问题随时问我！")

if __name__ == "__main__":
    main()