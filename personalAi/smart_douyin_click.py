#!/usr/bin/env python3
"""
智能抖音图标点击 - 可以学习和记忆图标位置
"""

import pyautogui
import time
import os
import json

class DouyinClicker:
    """抖音点击器，可以学习和记忆位置"""
    
    def __init__(self):
        self.config_file = "douyin_config.json"
        self.position = self.load_position()
        
    def load_position(self):
        """加载保存的位置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return None
    
    def save_position(self, x, y):
        """保存位置"""
        with open(self.config_file, 'w') as f:
            json.dump({"x": x, "y": y}, f)
        print(f"已保存抖音位置: ({x}, {y})")
    
    def learn_position(self):
        """学习抖音图标位置"""
        print("=== 学习抖音图标位置 ===")
        print("请将鼠标移动到抖音图标上，等待5秒...")
        print("(将鼠标移动到屏幕左上角可取消)")
        
        try:
            # 等待用户移动鼠标
            time.sleep(5)
            
            # 获取当前位置
            x, y = pyautogui.position()
            print(f"检测到位置: ({x}, {y})")
            
            # 确认
            confirm = input("这是抖音图标位置吗？(y/n): ").lower()
            if confirm == 'y':
                self.save_position(x, y)
                return x, y
            else:
                print("取消学习")
                return None
                
        except pyautogui.FailSafeException:
            print("学习取消（鼠标移动到左上角）")
            return None
    
    def click_douyin(self):
        """点击抖音图标"""
        if not self.position:
            print("尚未学习抖音位置，请先学习")
            if self.learn_position():
                return self.click_douyin()
            else:
                return False
        
        x = self.position["x"]
        y = self.position["y"]
        
        print(f"=== 点击抖音图标 ===")
        print(f"使用保存的位置: ({x}, {y})")
        print("3秒后开始...")
        
        for i in range(3, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        try:
            # 移动到位置
            pyautogui.moveTo(x, y, duration=0.3)
            
            # 双击
            pyautogui.doubleClick()
            
            print("[OK] 已双击抖音图标")
            print("等待抖音启动...")
            time.sleep(2)
            
            return True
            
        except pyautogui.FailSafeException:
            print("[WARN] 操作取消（安全停止）")
            return False
        except Exception as e:
            print(f"[ERROR] 操作失败: {e}")
            return False
    
    def test_position(self):
        """测试当前位置"""
        if not self.position:
            print("没有保存的位置")
            return False
        
        x = self.position["x"]
        y = self.position["y"]
        
        print(f"测试位置: ({x}, {y})")
        print("将鼠标移动到这个位置（不点击）")
        
        try:
            pyautogui.moveTo(x, y, duration=1)
            print("鼠标已移动到该位置")
            print("请检查是否在抖音图标上")
            
            answer = input("位置正确吗？(y/n): ").lower()
            return answer == 'y'
            
        except Exception as e:
            print(f"测试失败: {e}")
            return False

def main():
    """主函数"""
    print("智能抖音点击器")
    print("=" * 50)
    
    clicker = DouyinClicker()
    
    while True:
        print("\n请选择操作:")
        print("1. 学习抖音图标位置")
        print("2. 点击抖音图标")
        print("3. 测试当前位置")
        print("4. 显示当前保存的位置")
        print("5. 退出")
        
        choice = input("请输入选择 (1-5): ").strip()
        
        if choice == '1':
            clicker.learn_position()
        elif choice == '2':
            clicker.click_douyin()
        elif choice == '3':
            clicker.test_position()
        elif choice == '4':
            if clicker.position:
                print(f"当前保存的位置: {clicker.position}")
            else:
                print("尚未保存位置")
        elif choice == '5':
            print("再见！")
            break
        else:
            print("无效选择")

if __name__ == "__main__":
    # 设置pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.5
    
    main()