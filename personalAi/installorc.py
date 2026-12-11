# install_tesseract.py
import os
import platform
import subprocess

def install_tesseract():
    system = platform.system()
    
    if system == "Windows":
        print("请手动下载安装 Tesseract OCR:")
        print("https://github.com/UB-Mannheim/tesseract/wiki")
        print("下载 tesseract-ocr-w64-setup-5.3.3.20231005.exe")
        print("\n安装时勾选中文语言包，并添加到PATH")
        
        # 检查是否已安装
        try:
            result = subprocess.run(['tesseract', '--version'], 
                                   capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Tesseract 已安装")
                return True
        except:
            pass
    
    elif system == "Linux":
        os.system("sudo apt-get update")
        os.system("sudo apt-get install tesseract-ocr")
        os.system("sudo apt-get install tesseract-ocr-chi-sim")
    
    elif system == "Darwin":  # macOS
        os.system("brew install tesseract")
        os.system("brew install tesseract-lang")
    
    return False

if __name__ == "__main__":
    install_tesseract()