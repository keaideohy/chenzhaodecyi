# test_control.py
from control.mouse_keyboard import MouseKeyboard
from control.software_launcher import SoftwareLauncher
import time

def test_software_launcher():
    """测试软件启动器"""
    launcher = SoftwareLauncher()
    
    print("="*50)
    print("测试软件启动器")
    print("="*50)
    
    # 测试查找软件
    softwares = ["wps", "notepad", "calc", "chrome"]
    for soft in softwares:
        path = launcher.find_software(soft)
        if path:
            print(f"✅ 找到 {soft}: {path}")
        else:
            print(f"❌ 找不到 {soft}")
    
    # 测试启动
    print("\n尝试启动记事本...")
    if launcher.launch("notepad"):
        time.sleep(2)
        
        # 测试键鼠控制
        mouse = MouseKeyboard()
        mouse.type_text("Hello, this is a test!")
        time.sleep(1)
        mouse.hotkey('ctrl', 's')  # 保存
        time.sleep(1)
        mouse.press('enter')

def test_mouse_keyboard():
    """测试键鼠控制"""
    mouse = MouseKeyboard()
    
    print("\n" + "="*50)
    print("测试键鼠控制")
    print("="*50)
    
    # 获取屏幕尺寸
    width, height = mouse.get_screen_size()
    print(f"屏幕尺寸: {width} x {height}")
    
    # 移动鼠标
    mouse.move_to(width//2, height//2)
    print(f"当前位置: {mouse.get_position()}")
    
    # 点击
    mouse.click()
    time.sleep(1)
    
    # 右键
    mouse.right_click()
    time.sleep(1)
    
    # 打字
    mouse.type_text("测试文字")

if __name__ == "__main__":
    print("选择测试模式:")
    print("1. 测试软件启动")
    print("2. 测试键鼠控制")
    print("3. 全部测试")
    
    choice = input("请选择 (1-3): ").strip()
    
    if choice == '1':
        test_software_launcher()
    elif choice == '2':
        test_mouse_keyboard()
    elif choice == '3':
        test_software_launcher()
        test_mouse_keyboard()




