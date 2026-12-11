# fix_pillow.py
import subprocess
import sys
import platform

def fix_pillow():
    print("="*60)
    print("🔧 Pillow 安装修复工具")
    print("="*60)
    
    print(f"Python 版本: {sys.version}")
    print(f"系统: {platform.system()}")
    
    # 尝试不同的安装方法
    methods = [
        ("最新版", ["pillow"]),
        ("指定版本 10.2.0", ["pillow==10.2.0"]),
        ("不编译二进制", ["--no-binary", "pillow", "pillow"]),
    ]
    
    for method_name, args in methods:
        print(f"\n📦 尝试方法: {method_name}")
        cmd = [sys.executable, "-m", "pip", "install"] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ 成功！")
            # 验证
            verify = subprocess.run(
                [sys.executable, "-c", "from PIL import Image; print('Pillow OK')"],
                capture_output=True, text=True
            )
            if verify.returncode == 0:
                print("✅ 验证通过")
                return
        else:
            print(f"❌ 失败: {result.stderr[:200]}...")
    
    print("\n" + "="*60)
    print("所有自动方法都失败了，建议：")
    print("1. 安装 Python 3.10 (推荐)")
    print("2. 使用 conda 环境")
    print("3. 安装 Visual C++ Build Tools")
    print("="*60)

if __name__ == "__main__":
    fix_pillow()